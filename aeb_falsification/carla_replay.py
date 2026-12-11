"""Replay the validation cases in CARLA and compare them with our simulator.

This is step 1 of the CARLA plan in ``report/validation_limitations_future.md``:
vehicle dynamics only. Each case runs on a straight CARLA lane with a real vehicle
model and a walker. The controller under test and the sensor model are ours: the
controller reads the ground-truth gap from actor positions with our delay and noise
applied, using the same noise seed as the saved scenario. Any difference from our
simulator is therefore due to vehicle dynamics: tyre model, brake response,
transmission and bounding boxes.

Road friction is applied by scaling every wheel's ``tire_friction`` by ``mu``. CARLA's
tyre friction is not the same quantity as our ``mu``, so the measured peak
deceleration of every run is reported alongside the outcome.

Usage (with a CARLA 0.9.15 server running on ``--host``/``--port``)::

    python -m aeb_falsification.carla_replay --output-dir experiment_results/carla_replay

Only ``run_carla`` needs the ``carla`` package; the helpers below do not.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from .controller import compute_ttc, controller_step
from .models import ControllerConfig, ControllerMode, Scenario, SimulationConfig
from .simulator import simulate

DEFAULT_CASES = Path("experiment_results/validation_demo/cases.json")
DEFAULT_OUTPUT_DIR = Path("experiment_results/carla_replay")
KMH = 3.6


# --------------------------------------------------------------------------- pure helpers

class DelayedNoisySensor:
    """Our simulator's range sensor: delayed by interpolation, then Gaussian noise.

    It draws one normal sample per call from ``default_rng(seed)``, in the same order
    as ``simulator.simulate``, so a replay sees the same noise sequence.
    """

    def __init__(self, delay: float, noise_std: float, seed: int):
        self.delay = float(delay)
        self.noise_std = float(noise_std)
        self.rng = np.random.default_rng(seed)
        self.times: list[float] = []
        self.gaps: list[float] = []

    def measure(self, time: float, true_gap: float) -> float:
        self.times.append(float(time))
        self.gaps.append(float(true_gap))
        delayed = float(np.interp(max(0.0, time - self.delay), self.times, self.gaps))
        return max(0.0, delayed + self.rng.normal(0.0, self.noise_std))


@dataclass
class PedalController:
    """Track an acceleration command with throttle and brake.

    Feedforward inverts a measured pedal map: ``brake_pedals`` and the steady
    decelerations ``brake_decels`` (m/s^2, positive, increasing) they produce on a dry
    road. Feedback tracks a speed reference that integrates the commanded acceleration
    from the moment the command last changed, so it corrects the average deceleration
    without differentiating a noisy speed signal. The reference may lead the measured
    speed by at most ``max_lead`` (m/s), so when the tyres cap braking the controller
    asks for full brake without winding up.
    """

    brake_decels: tuple
    brake_pedals: tuple
    full_throttle_accel: float = 4.0
    kv: float = 4.0  # m/s^2 of extra deceleration per m/s of speed error
    ki: float = 2.0
    max_lead: float = 1.5
    v_ref: float | None = None
    last_command: float | None = None
    integral: float = 0.0

    def reset(self) -> None:
        self.v_ref = None
        self.last_command = None
        self.integral = 0.0

    def brake_for(self, deceleration: float) -> float:
        if deceleration >= self.brake_decels[-1]:
            return 1.0
        return float(np.interp(deceleration, self.brake_decels, self.brake_pedals))

    def step(self, command: float, speed: float, dt: float) -> tuple[float, float]:
        """Return (throttle, brake), each in [0, 1], for the next ``dt`` seconds."""
        if self.v_ref is None or command != self.last_command:
            self.v_ref = speed
            self.integral = 0.0
        self.last_command = command
        self.v_ref = float(np.clip(self.v_ref, speed - self.max_lead, speed + self.max_lead))
        error = speed - self.v_ref  # positive: faster than the reference, brake harder
        self.integral = float(np.clip(self.integral + error * dt, -1.0, 1.0))
        correction = self.kv * error + self.ki * self.integral
        self.v_ref = max(0.0, self.v_ref + command * dt)
        if command < 0.0:
            return 0.0, float(np.clip(self.brake_for(max(0.0, -command + correction)), 0.0, 1.0))
        throttle = (command - correction) / self.full_throttle_accel
        return float(np.clip(throttle, 0.0, 1.0)), 0.0


def lane_keeping_steer(lateral_offset: float, heading_error: float, k_offset: float = 0.05,
                       k_heading: float = 0.8, limit: float = 0.25) -> float:
    """Steering command that holds the car on the pedestrian's line.

    ``lateral_offset`` (m) and ``heading_error`` (rad) are positive to the right of the
    line; CARLA's ``steer`` is positive to the right, so both are corrected leftward.
    """
    return float(np.clip(-(k_offset * lateral_offset + k_heading * heading_error), -limit, limit))


def along_track_gap(ego_xyz, walker_xyz, forward_xyz, ego_half_length: float,
                    walker_half_length: float) -> float:
    """Bumper-to-body gap measured along the lane direction."""
    offset = np.asarray(walker_xyz, float) - np.asarray(ego_xyz, float)
    forward = np.asarray(forward_xyz, float)
    forward = forward / np.linalg.norm(forward)
    return float(offset @ forward) - ego_half_length - walker_half_length


@dataclass
class Episode:
    """One closed-loop run, in CARLA or in our simulator."""

    time: list[float] = field(default_factory=list)
    true_gap: list[float] = field(default_factory=list)
    measured_gap: list[float] = field(default_factory=list)
    ego_speed: list[float] = field(default_factory=list)
    accel: list[float] = field(default_factory=list)
    command: list[float] = field(default_factory=list)
    throttle: list[float] = field(default_factory=list)
    brake: list[float] = field(default_factory=list)
    mode: list[str] = field(default_factory=list)
    lateral_offset: list[float] = field(default_factory=list)  # CARLA only, m, + right
    walker_position_error: list[float] = field(default_factory=list)  # CARLA only, m, rendered - scheduled
    collision: bool = False
    impact_speed: float = 0.0


def summarize(episode: Episode, pedestrian_speed: float, config: SimulationConfig) -> dict:
    """Outcome with the same rules as ``monitor.classify_failure``."""
    gaps = np.asarray(episode.true_gap, float)
    speeds = np.asarray(episode.ego_speed, float)
    ttc = np.array([compute_ttc(g, v, pedestrian_speed) for g, v in zip(gaps, speeds)])
    finite = ttc[np.isfinite(ttc)]
    collision = episode.collision or bool(np.any(gaps <= config.collision_distance))
    min_gap = 0.0 if collision else float(gaps.min())
    min_ttc = 0.0 if collision else (float(finite.min()) if finite.size else math.inf)
    if collision:
        failure = "collision"
    elif min_gap < config.minimum_separation:
        failure = "unsafe_separation"
    elif min_ttc < config.minimum_ttc:
        failure = "unsafe_ttc"
    else:
        failure = None
    modes = list(episode.mode)
    emergency = next((t for t, m in zip(episode.time, modes) if m == "emergency_braking"), None)
    accel = np.asarray(episode.accel, float)
    lateral = np.asarray(episode.lateral_offset, float)
    walker = np.asarray(episode.walker_position_error, float)
    return {
        "failure_type": failure,
        "collision": collision,
        "impact_speed_kmh": episode.impact_speed * KMH if collision else 0.0,
        "min_gap": min_gap,
        "min_ttc": min_ttc,
        "emergency_time": emergency,
        "peak_deceleration": float(-accel.min()) if accel.size else 0.0,
        "max_lateral_offset": float(np.abs(lateral).max()) if lateral.size else None,
        "max_walker_position_error": float(np.abs(walker).max()) if walker.size else None,
        "warning_deceleration": mode_deceleration(episode, "warning"),
        "emergency_deceleration": mode_deceleration(episode, "emergency_braking"),
    }


def mode_deceleration(episode: Episode, mode: str, settle: float = 0.3,
                      min_speed: float = 1.5) -> float | None:
    """Mean deceleration (m/s^2) in the first stretch of ``mode`` while the car moves.

    The first ``settle`` seconds after entering the mode (brake build-up) are skipped;
    ``None`` if less than 0.2 s remains.
    """
    times = np.asarray(episode.time, float)
    modes = np.asarray(episode.mode)
    speeds = np.asarray(episode.ego_speed, float)
    accel = np.asarray(episode.accel, float)
    entries = np.where(modes == mode)[0]
    if not entries.size:
        return None
    start = entries[0]
    end = start
    while end + 1 < len(modes) and modes[end + 1] == mode:
        end += 1
    keep = [i for i in range(start, end + 1)
            if times[i] >= times[start] + settle and speeds[i] > min_speed]
    return float(-accel[keep].mean()) if len(keep) >= 4 else None


def describe(summary: dict) -> str:
    if summary["collision"]:
        return f"collision at {summary['impact_speed_kmh']:.1f} km/h"
    text = f"min gap {summary['min_gap']:.2f} m, min TTC {summary['min_ttc']:.2f} s"
    return f"{text} ({summary['failure_type'].replace('_', ' ')})" if summary["failure_type"] else f"safe, {text}"


def simulator_episode(scenario: Scenario, config: SimulationConfig) -> tuple[Episode, dict]:
    """Our simulator's run of the same scenario, in the same format."""
    result = simulate(scenario, config)
    trace = result.trace
    end = len(trace.time)
    if trace.collision:
        end = int(np.argmax(np.asarray(trace.controller_mode) == "terminal_collision")) or end
    episode = Episode(
        time=trace.time[:end].tolist(),
        true_gap=trace.true_distance[:end].tolist(),
        measured_gap=trace.measured_distance[:end].tolist(),
        ego_speed=trace.ego_speed[:end].tolist(),
        accel=trace.brake_command[:end].tolist(),
        command=trace.brake_command[:end].tolist(),
        mode=[str(m) for m in trace.controller_mode[:end]],
        collision=trace.collision,
        impact_speed=trace.impact_speed,
    )
    return episode, summarize(episode, scenario.pedestrian_speed, config)


# --------------------------------------------------------------------------- CARLA

def _straight_spawn(world_map, length: float = 220.0, step: float = 5.0):
    """First driving-lane waypoint with ``length`` metres of straight lane ahead."""
    for start in world_map.generate_waypoints(10.0):
        if start.is_junction:
            continue
        yaw = start.transform.rotation.yaw
        current, ok = start, True
        for _ in range(int(length / step)):
            nxt = current.next(step)
            if not nxt:
                ok = False
                break
            current = nxt[0]
            turn = (current.transform.rotation.yaw - yaw + 180.0) % 360.0 - 180.0
            if current.is_junction or abs(turn) > 0.5:
                ok = False
                break
        if ok:
            return start
    raise RuntimeError("no straight lane of the required length on this map")


class CarlaSession:
    """Connection, synchronous settings and the spawn lane, shared by all runs."""

    def __init__(self, host: str, port: int, town: str, dt: float, vehicle: str):
        import carla  # noqa: PLC0415  (optional dependency)

        self.carla = carla
        self.client = carla.Client(host, port)
        self.client.set_timeout(60.0)
        # Reload the map so no actor from an earlier, interrupted session is left behind.
        world = self.client.load_world(town)
        self.world = world
        self.original_settings = world.get_settings()
        settings = world.get_settings()
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = dt
        settings.substepping = True
        settings.max_substep_delta_time = 0.005
        settings.max_substeps = 10
        world.apply_settings(settings)
        self.dt = dt
        self.brake_scale = 1.0
        self.tire_per_mu = 3.5  # CARLA default tyre friction; replaced by calibrate_brakes
        self.blueprints = world.get_blueprint_library()
        self.vehicle_bp = self.blueprints.find(vehicle)
        self.walker_bp = self.blueprints.filter("walker.pedestrian.*")[0]
        if self.walker_bp.has_attribute("is_invincible"):
            self.walker_bp.set_attribute("is_invincible", "false")
        self.spawn = _straight_spawn(world.get_map())

    def close(self) -> None:
        self.world.apply_settings(self.original_settings)

    def tick(self) -> None:
        self.world.tick()


def _forward(transform):
    v = transform.get_forward_vector()
    return np.array([v.x, v.y, v.z])


def _xyz(location):
    return np.array([location.x, location.y, location.z])


SPIN_UP_TICKS = 40  # 2 s held at the initial speed before the run starts
# ``set_target_velocity`` does not move the automatic gearbox, which stays in first gear
# and engine-brakes at about 8 m/s^2. Every run therefore holds a fixed top gear, in
# which coasting loses about 0.5 m/s^2, close to our simulator's drag-free coasting.
GEAR = 6
GRAVITY = 9.81


def _control(carla, throttle: float = 0.0, brake: float = 0.0, hand_brake: bool = False,
             steer: float = 0.0):
    return carla.VehicleControl(throttle=throttle, brake=brake, hand_brake=hand_brake,
                                steer=steer, manual_gear_shift=True, gear=GEAR)


def _lane_state(session: CarlaSession, ego) -> tuple[float, float]:
    """Lateral offset (m) and heading error (rad) of the ego vehicle from the spawn line."""
    base = session.spawn.transform
    right = base.get_right_vector()
    right = np.array([right.x, right.y, right.z])
    offset = float((_xyz(ego.get_location()) - _xyz(base.location)) @ right)
    heading = float(np.arcsin(np.clip(_forward(ego.get_transform()) @ right, -1.0, 1.0)))
    return offset, heading


def _steer(session: CarlaSession, ego) -> float:
    return lane_keeping_steer(*_lane_state(session, ego))


def _spawn_ego(session: CarlaSession, road_friction: float):
    """Spawn the ego vehicle with calibrated tyre friction and the session's brake torque.

    Tyre friction is ``session.tire_per_mu * road_friction``, chosen so that the
    friction-limited deceleration is ``road_friction * g`` (see ``calibrate_brakes``).
    """
    carla = session.carla
    base = session.spawn.transform
    ego = session.world.spawn_actor(session.vehicle_bp,
                                    carla.Transform(base.location + carla.Location(z=0.3), base.rotation))
    physics = ego.get_physics_control()
    wheels = physics.wheels
    for wheel in wheels:
        wheel.tire_friction = session.tire_per_mu * road_friction
        wheel.max_brake_torque *= session.brake_scale
    physics.wheels = wheels
    ego.apply_physics_control(physics)
    return ego


def _spin_up(session: CarlaSession, ego, speed: float, on_tick=None) -> None:
    """Settle the vehicle, then hold it at ``speed`` for ``SPIN_UP_TICKS`` ticks."""
    carla = session.carla
    forward = _forward(session.spawn.transform)
    ego.apply_control(_control(carla, brake=1.0, hand_brake=True))
    for _ in range(30):
        session.tick()
        if on_tick:
            on_tick()
    for _ in range(SPIN_UP_TICKS):
        ego.apply_control(_control(carla, steer=_steer(session, ego)))
        ego.set_target_velocity(carla.Vector3D(*(forward * speed)))
        session.tick()
        if on_tick:
            on_tick()
    ego.set_target_velocity(carla.Vector3D(*(forward * speed)))


def run_carla(session: CarlaSession, scenario: Scenario, config: SimulationConfig,
              pedals: PedalController, record_dir: Path | None = None) -> Episode:
    """One closed-loop run of ``scenario`` in CARLA."""
    carla = session.carla
    world = session.world
    base = session.spawn.transform
    forward = _forward(base)
    ego = _spawn_ego(session, scenario.road_friction)
    actors = [ego]
    try:
        ego_half = ego.bounding_box.extent.x
        # Spawn the walker well ahead; it is moved to the exact gap after the spin-up.
        far = scenario.ego_speed * SPIN_UP_TICKS * config.dt + scenario.pedestrian_distance + 20.0
        ahead = base.location + carla.Location(*(forward * far))
        walker = world.spawn_actor(session.walker_bp, carla.Transform(ahead + carla.Location(z=1.0), base.rotation))
        actors.append(walker)
        walker_half = walker.bounding_box.extent.x

        collisions: list[float] = []
        sensor = world.spawn_actor(session.blueprints.find("sensor.other.collision"),
                                   carla.Transform(), attach_to=ego)
        actors.append(sensor)
        sensor.listen(lambda event: collisions.append(event.other_actor.id))

        camera_frames = None
        if record_dir is not None:
            import queue  # noqa: PLC0415
            cam_bp = session.blueprints.find("sensor.camera.rgb")
            cam_bp.set_attribute("image_size_x", "1280")
            cam_bp.set_attribute("image_size_y", "720")
            cam_bp.set_attribute("fov", "70")
            camera = world.spawn_actor(
                cam_bp, carla.Transform(carla.Location(x=-9.0, z=4.0), carla.Rotation(pitch=-14.0)),
                attach_to=ego)
            actors.append(camera)
            camera_frames = queue.Queue()
            camera.listen(camera_frames.put)
            record_dir.mkdir(parents=True, exist_ok=True)

        walker.apply_control(carla.WalkerControl(direction=carla.Vector3D(*forward), speed=0.0))
        drain = (lambda: camera_frames.get(timeout=10.0)) if camera_frames is not None else None
        _spin_up(session, ego, scenario.ego_speed, drain)
        # The walker moves kinematically: its physics is off and it is placed on the ego's
        # line at exactly the saved speed every step. CARLA's walker physics otherwise
        # lags the commanded speed for seconds after placement. The walk command only
        # drives the animation.
        walker_z = walker.get_location().z
        walker.set_simulate_physics(False)
        walker.apply_control(carla.WalkerControl(direction=carla.Vector3D(*forward),
                                                 speed=scenario.pedestrian_speed))
        line_start = _xyz(base.location)
        right = base.get_right_vector()
        right = np.array([right.x, right.y, right.z])
        ego_now = _xyz(ego.get_location())
        ego_along = float((ego_now - line_start) @ forward) + scenario.ego_speed * config.dt
        walker_start = ego_along + scenario.pedestrian_distance + ego_half + walker_half

        def place_walker(time: float) -> None:
            spot = line_start + forward * (walker_start + scenario.pedestrian_speed * time)
            walker.set_transform(carla.Transform(
                carla.Location(x=float(spot[0]), y=float(spot[1]), z=walker_z), base.rotation))

        place_walker(0.0)
        ego.apply_control(_control(carla, steer=_steer(session, ego)))
        session.tick()
        if drain:
            drain()

        controller_config = ControllerConfig(
            target_speed=config.target_speed, warning_ttc=config.warning_ttc,
            emergency_ttc=config.emergency_ttc, minimum_separation=config.minimum_separation,
            resume_distance=config.resume_distance,
            maximum_acceleration=config.maximum_acceleration,
            normal_braking=config.normal_braking, emergency_braking=config.emergency_braking,
            friction_factor=1.0,  # CARLA's tyres, not the controller, limit deceleration
        )
        sensor_model = DelayedNoisySensor(scenario.sensor_delay, scenario.sensor_noise_std, scenario.seed)
        pedals.reset()
        mode = ControllerMode.CRUISING
        episode = Episode()
        previous_speed = None
        steps = int(math.ceil(config.horizon / config.dt))
        for i in range(steps + 1):
            t = i * config.dt
            speed = float(_xyz(ego.get_velocity()) @ forward)
            # The gap uses the pedestrian's exact scheduled position; the rendered walker
            # can lag it by a frame, which is logged as a check.
            intended = line_start + forward * (walker_start + scenario.pedestrian_speed * t)
            gap = along_track_gap(_xyz(ego.get_location()), intended, forward, ego_half, walker_half)
            accel = 0.0 if previous_speed is None else (speed - previous_speed) / config.dt
            previous_speed = speed
            rendered = float((_xyz(walker.get_location()) - line_start) @ forward)
            episode.walker_position_error.append(rendered - float((intended - line_start) @ forward))
            offset, heading = _lane_state(session, ego)
            episode.lateral_offset.append(offset)
            measured = sensor_model.measure(t, gap)
            command, mode = controller_step(measured, speed, scenario.pedestrian_speed,
                                            controller_config, mode)
            throttle, brake = pedals.step(command, speed, config.dt)
            for name, value in (("time", t), ("true_gap", gap), ("measured_gap", measured),
                                ("ego_speed", speed), ("accel", accel), ("command", command),
                                ("throttle", throttle), ("brake", brake), ("mode", mode.value)):
                getattr(episode, name).append(value)
            if collisions or gap <= config.collision_distance:
                episode.collision = True
                episode.impact_speed = max(0.0, speed)
                break
            ego.apply_control(_control(carla, throttle, brake, steer=lane_keeping_steer(offset, heading)))
            place_walker(t + config.dt)
            session.tick()
            if camera_frames is not None:
                image = camera_frames.get(timeout=10.0)
                image.save_to_disk(str(record_dir / f"{i:05d}.png"))
        return episode
    finally:
        for actor in reversed(actors):
            if actor.type_id.startswith("sensor"):
                actor.stop()
            actor.destroy()
        session.tick()


def braking_deceleration(session: CarlaSession, road_friction: float = 1.0, brake: float = 1.0,
                         speed: float = 20.0) -> float:
    """Steady deceleration (m/s^2) at a fixed brake pedal: slope of speed from 16 to 4 m/s."""
    carla = session.carla
    forward = _forward(session.spawn.transform)
    ego = _spawn_ego(session, road_friction)
    try:
        _spin_up(session, ego, speed)
        times, speeds = [], []
        for tick in range(400):
            ego.apply_control(_control(carla, brake=brake, steer=_steer(session, ego)))
            session.tick()
            v = float(_xyz(ego.get_velocity()) @ forward)
            if 4.0 <= v <= 16.0:
                times.append(tick * session.dt)
                speeds.append(v)
            if v < 4.0:
                break
        return float(-np.polyfit(times, speeds, 1)[0]) if len(times) >= 3 else float("nan")
    finally:
        ego.destroy()
        for _ in range(3):
            session.tick()


def calibrate_brakes(session: CarlaSession, brake_scale: float = 6.0) -> dict:
    """Make CARLA's braking physically meaningful and measure it.

    CARLA's default ``vehicle.lincoln.mkz_2020`` is brake-torque limited at about
    5 m/s^2 whatever the tyre friction, and its default tyres allow about 24 m/s^2.
    So (1) brake torque is scaled by ``brake_scale`` so the tyres, not the brakes,
    are the limit; (2) the friction-limited deceleration per unit of CARLA tyre friction
    is measured, and tyre friction is set so that the limit equals ``mu * g``;
    (3) the pedal map (steady deceleration at several brake pedal settings, dry road)
    is measured for the pedal controller's feedforward.
    """
    session.brake_scale = brake_scale
    session.tire_per_mu = 1.0
    per_unit = braking_deceleration(session, road_friction=1.0)  # tyre friction 1.0
    session.tire_per_mu = GRAVITY / per_unit
    pedals = (0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14, 0.16)
    decels = [braking_deceleration(session, road_friction=1.0, brake=p) for p in pedals]
    by_friction = {mu: braking_deceleration(session, mu) for mu in (1.0, 0.75, 0.5, 0.35)}
    print(f"tyre friction 1.0 limits braking to {per_unit:.2f} m/s^2; "
          f"using {session.tire_per_mu:.3f} x mu", flush=True)
    print("pedal map: " + ", ".join(f"{p:.2f}->{d:.2f}" for p, d in zip(pedals, decels)), flush=True)
    for mu, decel in by_friction.items():
        print(f"friction {mu}: {decel:.2f} m/s^2 at full brake "
              f"(target {GRAVITY * mu:.2f}; our model {8 * min(mu, 1):.2f})", flush=True)
    # Monotone table from 0, dropping points at the friction limit.
    table_p, table_d = [0.0], [0.0]
    for p, d in zip(pedals, decels):
        if np.isfinite(d) and d > table_d[-1] + 0.05 and d < 0.97 * by_friction[1.0]:
            table_p.append(p)
            table_d.append(d)
    table_p.append(1.0)
    table_d.append(by_friction[1.0])
    return {"brake_scale": brake_scale, "decel_per_unit_tire_friction": per_unit,
            "tire_per_mu": session.tire_per_mu,
            "pedal_map": {"pedals": table_p, "decels": table_d, "raw": dict(zip(pedals, decels))},
            "full_brake_by_friction": by_friction}


# --------------------------------------------------------------------------- driver

def _plot(case_id: str, title: str, runs: dict, path: Path) -> None:
    import matplotlib  # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415

    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    styles = {"simulator": ("#2B5F9E", "-"), "carla": ("#B4520A", "-")}
    for label, (episode, kind) in runs.items():
        colour, _ = styles[kind]
        dash = "--" if "removed" in label else "-"
        axes[0].plot(episode.time, episode.true_gap, color=colour, ls=dash, label=label)
        axes[1].plot(episode.time, np.asarray(episode.ego_speed) * KMH, color=colour, ls=dash, label=label)
    axes[0].axhline(2.0, color="grey", ls=":", lw=1)
    axes[0].set_ylabel("True gap (m)")
    axes[1].set_ylabel("Ego speed (km/h)")
    axes[1].set_xlabel("Time (s)")
    axes[0].legend(fontsize=8)
    axes[0].set_title(f"{case_id}: {title}")
    for ax in axes:
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _encode(frames_dir: Path, path: Path, fps: int) -> None:
    import subprocess  # noqa: PLC0415
    import imageio_ffmpeg  # noqa: PLC0415
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(fps),
                    "-i", str(frames_dir / "%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "23", "-movflags", "+faststart", str(path)], check=True)


def tracking_check(session: CarlaSession, pedals: PedalController, road_friction: float,
                   speed: float = 20.0) -> dict:
    """Command 4 m/s^2 for 1.5 s, then 8 m/s^2 to rest; return the achieved means."""
    carla = session.carla
    forward = _forward(session.spawn.transform)
    ego = _spawn_ego(session, road_friction)
    try:
        _spin_up(session, ego, speed)
        pedals.reset()
        episode = Episode()
        previous = None
        for i in range(400):
            t = i * session.dt
            v = float(_xyz(ego.get_velocity()) @ forward)
            if v < 1.0:
                break
            command, mode = (-4.0, "warning") if t < 1.5 else (-8.0, "emergency_braking")
            episode.time.append(t)
            episode.ego_speed.append(v)
            episode.accel.append(0.0 if previous is None else (v - previous) / session.dt)
            episode.mode.append(mode)
            previous = v
            _, brake = pedals.step(command, v, session.dt)
            ego.apply_control(_control(carla, brake=brake, steer=_steer(session, ego)))
            session.tick()
        return {"warning": mode_deceleration(episode, "warning"),
                "emergency": mode_deceleration(episode, "emergency_braking")}
    finally:
        ego.destroy()
        for _ in range(3):
            session.tick()


def run_replay(cases_path: Path, output_dir: Path, host: str, port: int, town: str,
               vehicle: str, record: list[str], overwrite: bool = False) -> list[dict]:
    if output_dir.exists() and any(output_dir.iterdir()) and not overwrite:
        raise FileExistsError(f"{output_dir} is not empty; choose a new folder or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads(cases_path.read_text())
    config = SimulationConfig(**data["simulation"])
    session = CarlaSession(host, port, town, config.dt, vehicle)
    records = []
    try:
        brakes = calibrate_brakes(session)
        full_brake = brakes["full_brake_by_friction"][1.0]
        pedals = PedalController(brake_decels=tuple(brakes["pedal_map"]["decels"]),
                                 brake_pedals=tuple(brakes["pedal_map"]["pedals"]))
        brakes["tracking_check"] = {mu: tracking_check(session, pedals, mu) for mu in (1.0, 0.5)}
        for mu, result in brakes["tracking_check"].items():
            print(f"tracking check, friction {mu}: warning 4 -> {result['warning']}, "
                  f"emergency 8 -> {result['emergency']} m/s^2", flush=True)
        for case in data["cases"]:
            runs, row = {}, {"case_id": case["case_id"], "title": case["title"], "cause": case.get("cause")}
            variants = [("as found", case["scenario"])]
            if case.get("counterfactual_scenario") and case.get("removed_conditions"):
                variants.append(("cause removed", case["counterfactual_scenario"]))
            for label, params in variants:
                scenario = Scenario(**params)
                sim_episode, sim_summary = simulator_episode(scenario, config)
                frames = output_dir / "frames" / f"{case['case_id']}_{label.replace(' ', '_')}"
                carla_episode = run_carla(session, scenario, config, pedals,
                                          frames if case["case_id"] in record else None)
                carla_summary = summarize(carla_episode, scenario.pedestrian_speed, config)
                if case["case_id"] in record:
                    _encode(frames, output_dir / f"carla_{case['case_id']}_{label.replace(' ', '_')}.mp4",
                            int(round(1 / config.dt)))
                key = "found" if label == "as found" else "removed"
                row[key] = {"mu": round(scenario.road_friction, 2), "simulator": sim_summary, "carla": carla_summary,
                            "agree": sim_summary["failure_type"] == carla_summary["failure_type"]}
                runs[f"simulator, {label}"] = (sim_episode, "simulator")
                runs[f"CARLA, {label}"] = (carla_episode, "carla")
                (output_dir / "traces").mkdir(exist_ok=True)
                (output_dir / "traces" / f"{case['case_id']}_{key}.json").write_text(
                    json.dumps({"scenario": params, "carla": asdict(carla_episode),
                                "simulator": asdict(sim_episode)}))
                print(f"{case['case_id']} {label}: simulator {describe(sim_summary)}; "
                      f"CARLA {describe(carla_summary)}", flush=True)
            _plot(case["case_id"], case["title"], runs, output_dir / f"compare_{case['case_id']}.png")
            records.append(row)
    finally:
        session.close()

    meta = {"cases_file": str(cases_path), "town": town, "vehicle": vehicle,
            "full_brake_decel": full_brake, "brakes": brakes, "simulation": asdict(config),
            "cases": records}
    (output_dir / "results.json").write_text(json.dumps(meta, indent=1) + "\n")
    _write_markdown(meta, output_dir / "results.md")
    return records


def _write_markdown(meta: dict, path: Path) -> None:
    lines = [
        "# CARLA replay of the validation cases (vehicle dynamics)", "",
        f"CARLA map {meta['town']}, vehicle `{meta['vehicle']}`. Our controller and sensor model "
        "(delay, noise and seed as saved) run on the ground-truth gap; CARLA supplies the "
        "vehicle, tyres and walker. The car is held in a fixed top gear, so coasting is close to "
        "our drag-free model. CARLA's default car is brake-limited at about 5 m/s² whatever the "
        f"friction, so brake torque is scaled by {meta['brakes']['brake_scale']:g} and tyre "
        f"friction is set to {meta['brakes']['tire_per_mu']:.3f} × μ, so that the "
        "friction-limited deceleration is μ·g:", "",
        "| Friction μ | Full-brake deceleration in CARLA (m/s²) | Physical limit μ·g | "
        "Our model: 8 min(μ, 1) |",
        "|---|---|---|---|",
        *[f"| {mu} | {decel:.2f} | {GRAVITY * float(mu):.2f} | {8 * min(float(mu), 1):.2f} |"
          for mu, decel in meta["brakes"]["full_brake_by_friction"].items()],
        "",
        "| Case | Cause | As found: simulator | As found: CARLA | Same type | Cause removed: simulator "
        "| Cause removed: CARLA | Same type |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in meta["cases"]:
        found, removed = row["found"], row.get("removed")
        cells = [row["case_id"], (row["cause"] or "–").replace("_", " "),
                 describe(found["simulator"]), describe(found["carla"]), "yes" if found["agree"] else "**no**"]
        cells += ([describe(removed["simulator"]), describe(removed["carla"]),
                   "yes" if removed["agree"] else "**no**"] if removed else ["–", "–", "–"])
        lines.append("| " + " | ".join(cells) + " |")
    agree = sum(r["found"]["agree"] for r in meta["cases"])
    runs = [r[k]["carla"] for r in meta["cases"] for k in ("found", "removed") if k in r]
    lateral = max(s["max_lateral_offset"] for s in runs)
    walker = max(s["max_walker_position_error"] for s in runs)
    lines += ["", f"Same outcome type as found: {agree} of {len(meta['cases'])}.", "",
              f"Control checks over all {len(runs)} CARLA runs: the ego vehicle stayed within "
              f"{lateral:.2f} m of the pedestrian's line (lane keeping). The pedestrian moves at "
              "exactly its saved speed (kinematic placement; the gap uses its scheduled position), "
              f"and the rendered walker was within {walker:.2f} m of that position.", ""]
    fmt = lambda x: "–" if x is None else f"{x:.2f}"  # noqa: E731
    lines += ["## Braking tracking", "",
              "Before the replay: 4 m/s² for 1.5 s, then 8 m/s² to rest, from 20 m/s.", "",
              "| Friction μ | Warning, commanded 4 | Emergency, commanded min(8, μ·g) |", "|---|---|---|",
              *[f"| {mu} | {fmt(r['warning'])} | {fmt(r['emergency'])} (limit {min(8.0, GRAVITY * float(mu)):.2f}) |"
                for mu, r in meta["brakes"].get("tracking_check", {}).items()],
              "", "In the replay runs (mean while moving, first 0.3 s of each mode skipped):", "",
              "| Run | μ | Warning (commanded 4) | Emergency (commanded 8) |", "|---|---|---|---|"]
    for row in meta["cases"]:
        for key in ("found", "removed"):
            if key in row:
                s = row[key]["carla"]
                lines.append(f"| {row['case_id']} {key} | {row[key].get('mu', '–')} | "
                             f"{fmt(s['warning_deceleration'])} | {fmt(s['emergency_deceleration'])} |")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=2000)
    parser.add_argument("--town", default="Town04", help="a map with long straight lanes")
    parser.add_argument("--vehicle", default="vehicle.lincoln.mkz_2020")
    parser.add_argument("--record", nargs="*", default=["F2"],
                        help="case ids to film with a chase camera")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    run_replay(args.cases, args.output_dir, args.host, args.port, args.town, args.vehicle,
               args.record, args.overwrite)


if __name__ == "__main__":
    main()
