"""Validate representative failures and safe cases, and render a demo video.

Run:
    python -m aeb_falsification.validation_demo --output-dir <new folder>

This is the Task 3 validation done in our own simulator (CARLA was not run). It
picks up to ten saved failures, one for each failure type and cause, plus three
safe cases, and for each one:

1. replays the saved failure and checks the outcome matches what was saved;
2. re-simulates it with the cause removed (the counterfactual from
   ``failure_causes``) and checks it becomes safe;
3. checks the failure by hand: from the moment braking starts, how much gap
   is left if the car brakes as hard as the road allows.

Failures come from the frozen final runs by default
(``experiment_results/final/runs/budget_1000/failures.json``). From each
(failure type, cause) pair the most severe saved failure is chosen. Safe cases
are random scenarios (seeds 9000-10999, unused elsewhere): the closest call in
each of three groups (good conditions, low friction, poor sensor).

Writes ``cases.json``, ``cases.md``, one plot per case and a demo video. The
video is ``demo.mp4`` if ffmpeg is available (on PATH or through the
``imageio-ffmpeg`` package), otherwise ``demo.gif``.

Overwrite rule: if the output folder already has files, the script stops.
Pick a new folder, or add --overwrite to replace them.
"""

from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import asdict, dataclass
from math import isfinite
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import animation  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from .failure_causes import CAUSES, CONDITIONS, classify_cause  # noqa: E402
from .models import Scenario, SimulationConfig, SimulationResult  # noqa: E402
from .replay import replay  # noqa: E402
from .scenarios import sample_random_scenario  # noqa: E402
from .simulator import simulate  # noqa: E402

DEFAULT_FAILURES = Path("experiment_results/final/runs/budget_1000/failures.json")
DEFAULT_OUTPUT_DIR = Path("experiment_results/latest/validation_demo")
SAFE_SEEDS = range(9000, 11000)
CAR_LENGTH = 4.5

# (failure type or None for any, cause), in the order they appear in the demo.
FAILURE_BUCKETS: tuple[tuple[str | None, str], ...] = (
    ("collision", "low_friction"),
    ("collision", "sensor_delay"),
    ("collision", "friction_and_delay"),
    ("collision", "other_combination"),
    ("unsafe_separation", "low_friction"),
    ("unsafe_separation", "friction_and_delay"),
    ("unsafe_separation", "sensor_delay"),
    ("unsafe_ttc", "friction_and_delay"),
    ("unsafe_ttc", "sensor_delay"),
    (None, "sensor_noise"),
)

SAFE_GROUPS = (
    ("nominal", "good conditions",
     lambda s: s.road_friction >= 0.8 and s.sensor_delay <= 0.15 and s.sensor_noise_std <= 0.3),
    ("low_friction", "low friction, still safe", lambda s: s.road_friction < 0.5),
    ("degraded_sensor", "late, noisy sensor, still safe",
     lambda s: s.sensor_delay >= 0.3 and s.sensor_noise_std >= 0.5),
)

FAILURE_NAMES = {
    "collision": "Collision",
    "unsafe_separation": "Unsafe separation",
    "unsafe_ttc": "Unsafe TTC",
    None: "Safe",
}
MODE_COLORS = {
    "cruising": "#257de0",
    "warning": "#f2a600",
    "emergency_braking": "#d62828",
    "terminal_collision": "#3a3a3a",
}
CONDITION_TEXT = {
    "low_friction": ("friction", lambda s: f"{s.road_friction:.2f}"),
    "sensor_delay": ("delay", lambda s: f"{s.sensor_delay:.2f} s"),
    "sensor_noise": ("noise", lambda s: f"{s.sensor_noise_std:.2f} m"),
}


@dataclass
class Case:
    case_id: str
    kind: str  # "failure" or "safe"
    title: str
    source: str
    scenario: Scenario
    cause: str | None
    removed: tuple[str, ...]
    counterfactual: Scenario
    result: SimulationResult
    counterfactual_result: SimulationResult
    replay_matches: bool | None


# --------------------------------------------------------------------------- selection

def remove_conditions(scenario: Scenario, names) -> Scenario:
    for name in names:
        scenario = CONDITIONS[name][1](scenario)
    return scenario


def conditions_to_remove(cause: str, fixed: dict[str, bool]) -> tuple[str, ...]:
    """Smallest set of conditions whose removal shows the cause."""
    if cause in ("low_friction", "friction_and_delay"):
        return ("low_friction",)
    if cause in ("sensor_delay", "sensor_noise"):
        return (cause,)
    single = [name for name, works in fixed.items() if works]
    return tuple(single[:1]) if single else tuple(CONDITIONS)


def select_failures(data: dict, config: SimulationConfig, max_failures: int = 10) -> list[Case]:
    """Most severe saved failure for each (failure type, cause) bucket."""
    order = sorted(range(len(data["failures"])),
                   key=lambda i: (data["failures"][i]["outcome"]["search_score"], i))
    chosen: dict[tuple, tuple[dict, str, dict]] = {}
    for index in order:
        saved = data["failures"][index]
        failure_type = saved["outcome"]["failure_type"]
        open_buckets = [b for b in FAILURE_BUCKETS
                        if b not in chosen and b[0] in (None, failure_type)]
        if not open_buckets:
            continue
        cause, fixed, _ = classify_cause(Scenario(**saved["scenario"]), config)
        bucket = next((b for b in open_buckets if b[1] == cause), None)
        if bucket:
            chosen[bucket] = (saved, cause, fixed)
            if len(chosen) == len(FAILURE_BUCKETS):
                break
    cases = []
    for bucket in [b for b in FAILURE_BUCKETS if b in chosen][:max_failures]:
        saved, cause, fixed = chosen[bucket]
        result, matches = replay(saved, config)
        scenario = Scenario(**saved["scenario"])
        removed = conditions_to_remove(cause, fixed)
        counterfactual = remove_conditions(scenario, removed)
        cases.append(Case(
            case_id=f"F{len(cases) + 1}",
            kind="failure",
            title=f"{FAILURE_NAMES[result.failure_type]} · cause: {CAUSES[cause][0]}",
            source=f"{saved['method']}, run seed {saved['seed']}",
            scenario=scenario,
            cause=cause,
            removed=removed,
            counterfactual=counterfactual,
            result=result,
            counterfactual_result=simulate(counterfactual, config),
            replay_matches=matches,
        ))
    return cases


def select_safe_cases(config: SimulationConfig, seeds=SAFE_SEEDS) -> list[Case]:
    """The closest safe call in each safe group, among random scenarios."""
    best: dict[str, tuple[float, Scenario, SimulationResult]] = {}
    for seed in seeds:
        scenario = sample_random_scenario(seed)
        groups = [key for key, _, matches in SAFE_GROUPS if matches(scenario)]
        if not groups:
            continue
        result = simulate(scenario, config)
        if result.failure_type is not None:
            continue
        for key in groups:
            if key not in best or result.search_score < best[key][0]:
                best[key] = (result.search_score, scenario, result)
    cases = []
    for key, label, _ in SAFE_GROUPS:
        if key not in best:
            continue
        _, scenario, result = best[key]
        removed = tuple(name for name, (present, _) in CONDITIONS.items() if present(scenario))
        counterfactual = remove_conditions(scenario, removed)
        cases.append(Case(
            case_id=f"S{len(cases) + 1}",
            kind="safe",
            title=f"Safe · {label}",
            source=f"random scenario, seed {scenario.seed}",
            scenario=scenario,
            cause=None,
            removed=removed,
            counterfactual=counterfactual,
            result=result,
            counterfactual_result=simulate(counterfactual, config),
            replay_matches=None,
        ))
    return cases


# --------------------------------------------------------------------------- checks

def braking_check(result: SimulationResult, scenario: Scenario, config: SimulationConfig) -> dict | None:
    """Hand calculation of the outcome from the start of emergency braking.

    Once emergency braking starts it stays on while the car is closing, at a
    constant ``a = |emergency_braking| * min(friction, 1)``. With gap ``g`` and
    closing speed ``c`` at that moment, the closest gap is ``g - c^2 / (2a)``.
    If that is not positive the car hits the pedestrian with ego speed
    ``sqrt(c^2 - 2ag) + pedestrian_speed``. This is plain kinematics and does
    not use the simulator's integration, so it checks the simulator's numbers.
    Returns None if emergency braking never starts.
    """
    trace = result.trace
    modes = list(trace.controller_mode)
    emergency = [i for i, mode in enumerate(modes) if mode == "emergency_braking"]
    if not emergency:
        return None
    warning = next((i for i, mode in enumerate(modes) if mode == "warning"), None)
    i = emergency[0]
    gap = float(trace.true_distance[i])
    closing = max(0.0, float(trace.ego_speed[i]) - scenario.pedestrian_speed)
    deceleration = -config.emergency_braking * min(scenario.road_friction, 1.0)
    closest_gap = gap - closing ** 2 / (2.0 * deceleration)
    collision = closest_gap <= config.collision_distance
    impact = ((closing ** 2 - 2.0 * deceleration * (gap - config.collision_distance)) ** 0.5
              + scenario.pedestrian_speed) if collision else 0.0
    # The hand calculation covers this first approach only: it ends when the car
    # stops closing. Afterwards braking may release and the car approach again.
    stopped = np.flatnonzero(trace.ego_speed[i:] <= scenario.pedestrian_speed)
    first_end = i + int(stopped[0]) if stopped.size else len(trace.time) - 1
    return {
        "warning_time": None if warning is None or warning > i else float(trace.time[warning]),
        "emergency_time": float(trace.time[i]),
        "true_gap": gap,
        "sensed_gap": float(trace.measured_distance[i]),
        "closing_speed": closing,
        "deceleration": deceleration,
        "predicted_closest_gap": max(closest_gap, config.collision_distance),
        "predicted_collision": collision,
        "predicted_impact_speed_kmh": impact * 3.6,
        "simulated_closest_gap": float(np.min(trace.true_distance[i:first_end + 1])),
        "simulated_impact_speed_kmh": result.impact_speed * 3.6,
        "later_approach_closer": bool(result.min_distance < np.min(trace.true_distance[:first_end + 1]) - 1e-9),
    }


def check_agrees(check: dict | None, tolerance_m: float = 0.25, tolerance_kmh: float = 0.5) -> bool | None:
    """Whether the hand calculation and the simulator agree.

    The simulator samples the gap every dt, so its closest gap can sit slightly
    above the continuous minimum; contact is detected within the step.
    """
    if check is None:
        return None
    if check["predicted_collision"]:
        return abs(check["predicted_impact_speed_kmh"] - check["simulated_impact_speed_kmh"]) <= tolerance_kmh
    return (check["simulated_impact_speed_kmh"] == 0.0
            and 0.0 <= check["simulated_closest_gap"] - check["predicted_closest_gap"] <= tolerance_m)


def predicted_text(check: dict | None) -> str:
    if check is None:
        return "no emergency braking"
    if check["predicted_collision"]:
        return f"collision at {check['predicted_impact_speed_kmh']:.1f} km/h"
    return f"closest gap {check['predicted_closest_gap']:.2f} m"


def describe(result: SimulationResult) -> str:
    if result.collision:
        return f"collision at {result.impact_speed * 3.6:.1f} km/h"
    if result.failure_type == "unsafe_separation":
        return f"min gap {result.min_distance:.2f} m"
    if result.failure_type == "unsafe_ttc":
        return f"min TTC {result.min_ttc:.2f} s"
    ttc = f"{result.min_ttc:.2f} s" if isfinite(result.min_ttc) else "∞"
    return f"safe (min gap {result.min_distance:.2f} m, min TTC {ttc})"


def conditions_text(scenario: Scenario, names=CONDITIONS) -> str:
    return ", ".join(f"{CONDITION_TEXT[n][0]} {CONDITION_TEXT[n][1](scenario)}" for n in names)


def explain(case: Case, config: SimulationConfig) -> str:
    """One or two sentences comparing the case with its counterfactual."""
    found = braking_check(case.result, case.scenario, config)
    fixed = braking_check(case.counterfactual_result, case.counterfactual, config)
    names = [CONDITION_TEXT[n][0] for n in case.removed]
    removed = (" and ".join(names) if len(names) < 3
               else ", ".join(names[:-1]) + " and " + names[-1]) or "nothing"

    def sentence(check: dict) -> str:
        return (f"emergency braking starts at {check['emergency_time']:.2f} s with "
                f"{check['true_gap']:.1f} m true gap (sensed {check['sensed_gap']:.1f} m), closing at "
                f"{check['closing_speed']:.1f} m/s, braking at {check['deceleration']:.1f} m/s²")

    def outcome_text(check: dict, result: SimulationResult) -> str:
        text = f"By hand: {predicted_text(check)}; simulator: {describe(result)}."
        if check["later_approach_closer"]:
            text += (f" (The first approach ends {check['simulated_closest_gap']:.2f} m away; the "
                     f"gap then reopens past {config.resume_distance:g} m, braking releases and the "
                     f"car closes in again.)")
        return text

    if found is None:
        text = f"Emergency braking never starts; outcome: {describe(case.result)}."
    else:
        text = f"As found, {sentence(found)}. {outcome_text(found, case.result)}"
    if fixed is None:
        return f"{text} With {removed} removed, emergency braking is not needed: " \
               f"{describe(case.counterfactual_result)}."
    if found is not None:
        later = found["emergency_time"] - fixed["emergency_time"]
        if abs(later) > 1e-9:
            text += f" It starts {abs(later):.2f} s {'later' if later > 0 else 'earlier'} than"
            text += f" with {removed} removed."
    return (f"{text} With {removed} removed, {sentence(fixed)}. "
            f"{outcome_text(fixed, case.counterfactual_result)}")


def case_record(case: Case, config: SimulationConfig) -> dict:
    check = braking_check(case.result, case.scenario, config)
    cf_check = braking_check(case.counterfactual_result, case.counterfactual, config)
    return {
        "case_id": case.case_id,
        "kind": case.kind,
        "title": case.title,
        "source": case.source,
        "scenario": asdict(case.scenario),
        "failure_type": case.result.failure_type,
        "violated_properties": list(case.result.violated_properties),
        "outcome": describe(case.result),
        "impact_speed_kmh": case.result.impact_speed * 3.6,
        "min_distance": case.result.min_distance,
        "min_ttc": case.result.min_ttc if isfinite(case.result.min_ttc) else None,
        "cause": case.cause,
        "replay_matches": case.replay_matches,
        "hand_check": check,
        "hand_check_agrees": check_agrees(check),
        "removed_conditions": list(case.removed),
        "counterfactual_scenario": asdict(case.counterfactual),
        "counterfactual_failure_type": case.counterfactual_result.failure_type,
        "counterfactual_outcome": describe(case.counterfactual_result),
        "counterfactual_hand_check": cf_check,
        "counterfactual_hand_check_agrees": check_agrees(cf_check),
        "explanation": explain(case, config),
    }


def write_markdown(cases: list[Case], records: list[dict], path: Path, source: str) -> None:
    lines = [
        "# Validation cases",
        "",
        f"Failures: most severe saved failure per (failure type, cause) in `{source}`. "
        "Safe cases: closest safe call among random scenarios, seeds 9000–10999.",
        "",
        "| Case | Outcome | Ego speed | Initial gap | Ped. speed | Friction | Delay | Noise "
        "| Replays | By hand | Removed | Outcome then |",
        "|---|---|---:|---:|---:|---:|---:|---:|:-:|---|---|---|",
    ]
    marks = {True: "✓", False: "✗", None: "–"}
    for case, record in zip(cases, records):
        s = case.scenario
        by_hand = (f"{predicted_text(record['hand_check'])} "
                   f"{marks[record['hand_check_agrees']]}")
        removed = ", ".join(CONDITION_TEXT[n][0] for n in case.removed) or "–"
        lines.append(
            f"| {case.case_id} {case.title} | {record['outcome']} | {s.ego_speed * 3.6:.0f} km/h "
            f"| {s.pedestrian_distance:.1f} m | {s.pedestrian_speed:.2f} m/s | {s.road_friction:.2f} "
            f"| {s.sensor_delay:.2f} s | {s.sensor_noise_std:.2f} m | {marks[case.replay_matches]} "
            f"| {by_hand} | {removed} | {record['counterfactual_outcome']} |"
        )
    lines += [
        "",
        "*By hand*: closest gap or impact speed computed with plain kinematics from the start "
        "of emergency braking (constant deceleration, see `braking_check`); ✓ when it agrees "
        "with the simulator within 0.25 m or 0.5 km/h.",
    ]
    lines += ["", "## Explanations", ""]
    lines += [f"- **{c.case_id}** {r['explanation']}" for c, r in zip(cases, records)]
    path.write_text("\n".join(lines) + "\n")


# --------------------------------------------------------------------------- plots

def plot_case(case: Case, config: SimulationConfig, path: Path) -> None:
    """Gap, speed and command over time: as found against cause removed."""
    removed = ", ".join(CONDITION_TEXT[n][0] for n in case.removed) or "nothing"
    runs = ((case.result, "as found", "#d62828"),
            (case.counterfactual_result, f"{removed} removed", "#257de0"))
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
    for result, label, color in runs:
        t = result.trace
        axes[0].plot(t.time, t.true_distance, color=color, label=f"{label}: {describe(result)}")
        axes[0].plot(t.time, t.measured_distance, color=color, alpha=0.3, linewidth=0.8)
        axes[1].plot(t.time, t.ego_speed * 3.6, color=color)
        axes[2].step(t.time, t.brake_command, where="post", color=color)
    axes[0].axhline(config.minimum_separation, color="#555555", linestyle="--", linewidth=1)
    axes[0].set_ylabel("Gap (m)\nfaint: sensed")
    axes[0].legend(fontsize=8, frameon=False)
    axes[1].set_ylabel("Ego speed (km/h)")
    axes[2].set_ylabel("Command (m/s²)")
    axes[2].set_xlabel("Time (s)")
    for axis in axes:
        axis.grid(alpha=0.2)
        axis.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"{case.case_id}: {case.title}", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _end_index(case: Case, tail: float, config: SimulationConfig) -> int:
    """Index just after the closest approach of either run, plus ``tail`` seconds."""
    events = [int(np.argmin(r.trace.true_distance)) for r in (case.result, case.counterfactual_result)]
    steps = len(case.result.trace.time)
    return min(steps, max(events) + int(round(tail / config.dt)) + 1)


def _find_ffmpeg() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
    except ImportError:
        return None
    return imageio_ffmpeg.get_ffmpeg_exe()


def default_video_name() -> str:
    return "demo.mp4" if _find_ffmpeg() else "demo.gif"


class _Scene:
    """One video frame layout: header, two road views and the gap plot."""

    def __init__(self, config: SimulationConfig, dpi: int):
        self.config = config
        self.fig = plt.figure(figsize=(12.8, 7.2), dpi=dpi)
        grid = self.fig.add_gridspec(5, 1, height_ratios=(0.5, 1, 1, 1.9, 0.75),
                                     left=0.06, right=0.98, top=0.98, bottom=0.01, hspace=0.4)
        self.header = self.fig.add_subplot(grid[0])
        self.roads = [self.fig.add_subplot(grid[1]), self.fig.add_subplot(grid[2])]
        self.plot = self.fig.add_subplot(grid[3])
        self.caption_axis = self.fig.add_subplot(grid[4])

    def setup(self, case: Case, number: int, total: int, end: int) -> None:
        cfg = self.config
        self.case, self.end = case, end
        runs = (case.result, case.counterfactual_result)
        removed = ", ".join(CONDITION_TEXT[n][0] for n in case.removed)
        self.labels = (
            f"As found ({conditions_text(case.scenario)})",
            f"{removed.capitalize()} removed" if removed else "Ideal conditions",
        )
        for axis in (self.header, *self.roads, self.plot, self.caption_axis):
            axis.clear()
        self.header.axis("off")
        self.caption_axis.axis("off")
        self.header.text(0, 1.0, f"Case {number}/{total} · {case.case_id}: {case.title}",
                         fontsize=15, weight="bold", va="top")
        s = case.scenario
        self.header.text(0, 0.1, (
            f"Ego {s.ego_speed * 3.6:.0f} km/h, pedestrian {s.pedestrian_distance:.1f} m ahead "
            f"walking {s.pedestrian_speed:.1f} m/s · source: {case.source}"),
            fontsize=10.5, va="top", color="#444444")

        x_max = max(float(np.max(r.trace.pedestrian_position[:end])) for r in runs) + 4
        self.artists = []
        for axis, result, label in zip(self.roads, runs, self.labels):
            axis.set_xlim(-CAR_LENGTH - 2, x_max)
            axis.set_ylim(-2.6, 2.6)
            axis.set_yticks([])
            axis.tick_params(axis="x", labelsize=8)
            for side in ("top", "right", "left"):
                axis.spines[side].set_visible(False)
            axis.add_patch(Rectangle((-CAR_LENGTH - 2, -1.8), x_max + CAR_LENGTH + 2, 3.6,
                                     color="#e6e6e6", zorder=0))
            axis.plot([-CAR_LENGTH - 2, x_max], [0, 0], color="white", linestyle=(0, (6, 6)),
                      linewidth=2, zorder=1)
            axis.text(-CAR_LENGTH - 1.5, 2.45, label, fontsize=10, weight="bold", va="top")
            car = Rectangle((-CAR_LENGTH, -0.9), CAR_LENGTH, 1.8, zorder=3)
            axis.add_patch(car)
            (pedestrian,) = axis.plot([], [], "o", color="#0b0b0b", markersize=11, zorder=4)
            (sensed,) = axis.plot([], [], "o", mfc="none", mec="#d62828", mew=1.8,
                                  markersize=17, zorder=4)
            status = axis.text(x_max, 2.45, "", fontsize=10, ha="right", va="top",
                               family="monospace")
            verdict = axis.text(x_max, -2.5, "", fontsize=11, ha="right", va="bottom", weight="bold")
            self.artists.append((result, car, pedestrian, sensed, status, verdict))

        t_end = float(case.result.trace.time[end - 1])
        y_max = max(float(np.max(r.trace.true_distance[:end])) for r in runs) * 1.05
        self.plot.set_xlim(0, t_end)
        self.plot.set_ylim(0, y_max)
        self.plot.axhline(cfg.minimum_separation, color="#555555", linestyle="--", linewidth=1)
        self.plot.text(t_end, cfg.minimum_separation, f"  {cfg.minimum_separation:g} m minimum ",
                       fontsize=8, ha="right", va="bottom", color="#555555")
        self.lines = []
        for result, label, color in zip(runs, self.labels, ("#d62828", "#257de0")):
            (true_line,) = self.plot.plot([], [], color=color, linewidth=2, label=f"{label}: true gap")
            (sensed_line,) = self.plot.plot([], [], color=color, linewidth=0.9, alpha=0.4,
                                            label="sensed gap")
            self.lines.append((result, true_line, sensed_line))
        self.plot.set_xlabel("Time (s)")
        self.plot.set_ylabel("Gap to pedestrian (m)")
        self.plot.grid(alpha=0.2)
        self.plot.spines[["top", "right"]].set_visible(False)
        self.plot.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=2)
        self.cursor = self.plot.axvline(0, color="#888888", linewidth=0.8)
        self.caption = self.caption_axis.text(
            0, 1.05, "", transform=self.caption_axis.transAxes, fontsize=9.5, va="top", wrap=True)

    def update(self, step: int, caption: str = "") -> None:
        for result, car, pedestrian, sensed, status, verdict in self.artists:
            t = result.trace
            ego = float(t.ego_position[step])
            mode = str(t.controller_mode[step])
            car.set_x(ego - CAR_LENGTH)
            car.set_color(MODE_COLORS.get(mode, "#257de0"))
            pedestrian.set_data([t.pedestrian_position[step]], [0])
            sensed.set_data([ego + t.measured_distance[step]], [0])
            status.set_text(f"t={t.time[step]:4.2f} s  {t.ego_speed[step] * 3.6:5.1f} km/h  "
                            f"gap {t.true_distance[step]:5.1f} m  {mode.replace('_', ' ')}")
            done = step >= int(np.argmin(t.true_distance))
            verdict.set_text(describe(result).upper() if done else "")
            verdict.set_color("#2e7d32" if result.failure_type is None else "#d62828")
        for result, true_line, sensed_line in self.lines:
            t = result.trace
            true_line.set_data(t.time[:step + 1], t.true_distance[:step + 1])
            sensed_line.set_data(t.time[:step + 1], t.measured_distance[:step + 1])
        self.cursor.set_xdata([self.case.result.trace.time[step]] * 2)
        self.caption.set_text(caption)


def render_video(cases: list[Case], config: SimulationConfig, path: Path, fps: int = 20,
                 dpi: int = 100, intro_seconds: float = 3.0, tail_seconds: float = 1.5,
                 stride: int = 1) -> Path:
    """Animate every case: road view as found vs cause removed, gap over time."""
    if path.suffix == ".gif":
        writer = animation.PillowWriter(fps=fps)
    else:
        ffmpeg = _find_ffmpeg()
        if ffmpeg is None:
            raise RuntimeError("MP4 needs ffmpeg (or `pip install imageio-ffmpeg`); "
                               "use a .gif video path instead")
        matplotlib.rcParams["animation.ffmpeg_path"] = ffmpeg
        writer = animation.FFMpegWriter(fps=fps, codec="libx264",
                                        extra_args=["-pix_fmt", "yuv420p", "-crf", "23"])
    scene = _Scene(config, dpi)
    legend = ("Car colour: blue cruising, amber warning brake, red emergency brake, grey after "
              "contact. Black dot: pedestrian. Red ring: where the sensor places the pedestrian.")
    with writer.saving(scene.fig, str(path), dpi):
        for number, case in enumerate(cases, start=1):
            end = _end_index(case, tail_seconds, config)
            scene.setup(case, number, len(cases), end)
            removed = ", ".join(CONDITION_TEXT[n][0] for n in case.removed)
            intro = (f"Saved failure from {case.source}. Top: replayed as found. Bottom: the same "
                     f"scenario with {removed} removed." if case.kind == "failure" else
                     f"Safe random scenario (seed {case.scenario.seed}), the closest safe call in "
                     f"its group. Bottom: the same scenario with {removed or 'nothing'} removed.")
            for _ in range(max(1, int(intro_seconds * fps))):
                scene.update(0, f"{intro}\n{legend}")
                writer.grab_frame()
            for step in range(0, end, stride):
                scene.update(step, legend)
                writer.grab_frame()
            for _ in range(max(1, int(2 * intro_seconds * fps))):
                scene.update(end - 1, explain(case, config))
                writer.grab_frame()
    plt.close(scene.fig)
    return path


# --------------------------------------------------------------------------- entry point

def run_validation_demo(
    failures_path: str | Path = DEFAULT_FAILURES,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    overwrite: bool = False,
    max_failures: int = 10,
    safe_seeds=SAFE_SEEDS,
    video: str | None = "auto",
    **video_options,
) -> list[dict]:
    output = Path(output_dir)
    if output.exists() and any(output.iterdir()) and not overwrite:
        raise FileExistsError(f"{output} is not empty; choose a new folder or pass overwrite")
    data = json.loads(Path(failures_path).read_text())
    config = SimulationConfig(**data["simulation"])
    cases = select_failures(data, config, max_failures) + select_safe_cases(config, safe_seeds)
    if not cases:
        raise ValueError("no cases selected")
    records = [case_record(case, config) for case in cases]
    output.mkdir(parents=True, exist_ok=True)
    (output / "cases.json").write_text(json.dumps({
        "failures_file": str(failures_path),
        "simulation": asdict(config),
        "cases": records,
    }, indent=1) + "\n")
    write_markdown(cases, records, output / "cases.md", str(failures_path))
    for case in cases:
        plot_case(case, config, output / f"case_{case.case_id}.png")
    if video:
        name = default_video_name() if video == "auto" else video
        render_video(cases, config, output / name, **video_options)
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--failures", type=Path, default=DEFAULT_FAILURES,
                        help="failures.json to pick failures from")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--overwrite", action="store_true",
                        help="allow writing into a non-empty output folder")
    parser.add_argument("--max-failures", type=int, default=10)
    parser.add_argument("--video", default="auto",
                        help="video file name (.mp4 or .gif); 'auto' picks mp4 when ffmpeg exists")
    parser.add_argument("--no-video", action="store_true")
    parser.add_argument("--fps", type=int, default=20,
                        help="frames per second; 20 is real time at dt = 0.05 s")
    args = parser.parse_args()
    records = run_validation_demo(args.failures, args.output_dir, args.overwrite,
                                  args.max_failures, video=None if args.no_video else args.video,
                                  fps=args.fps)
    failures = [r for r in records if r["kind"] == "failure"]
    print(f"{len(failures)} failures, {len(records) - len(failures)} safe cases -> {args.output_dir}")
    for r in records:
        replays = {True: "replays", False: "REPLAY MISMATCH", None: "-"}[r["replay_matches"]]
        print(f"  {r['case_id']:3} {r['outcome']:38} {replays:8} | "
              f"{', '.join(r['removed_conditions']) or '-'} removed: {r['counterfactual_outcome']}")
    bad = [r for r in failures
           if not r["replay_matches"] or r["counterfactual_failure_type"] is not None]
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
