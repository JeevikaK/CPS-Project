import unittest

import numpy as np

from aeb_falsification.carla_replay import (
    DelayedNoisySensor,
    Episode,
    PedalController,
    lane_keeping_steer,
    along_track_gap,
    describe,
    simulator_episode,
    summarize,
)
from aeb_falsification.models import Scenario, SimulationConfig
from aeb_falsification.simulator import simulate

CONFIG = SimulationConfig()
SCENARIO = Scenario(ego_speed=17.6, pedestrian_distance=25.9, pedestrian_speed=2.0,
                    road_friction=0.75, sensor_delay=0.45, sensor_noise_std=0.28, seed=2657792742)


class SensorTest(unittest.TestCase):
    def test_matches_simulator_measurements(self):
        trace = simulate(SCENARIO, CONFIG).trace
        sensor = DelayedNoisySensor(SCENARIO.sensor_delay, SCENARIO.sensor_noise_std, SCENARIO.seed)
        alive = np.asarray(trace.controller_mode) != "terminal_collision"
        for t, gap, expected in zip(trace.time[alive], trace.true_distance[alive],
                                    trace.measured_distance[alive]):
            self.assertAlmostEqual(sensor.measure(t, gap), expected, places=12)

    def test_delay_without_noise(self):
        sensor = DelayedNoisySensor(0.1, 0.0, 1)
        readings = [sensor.measure(0.05 * i, 30.0 - i) for i in range(5)]
        self.assertEqual(readings, [30.0, 30.0, 30.0, 29.0, 28.0])


class PedalTest(unittest.TestCase):
    def test_feedforward_brake(self):
        pedals = PedalController(brake_decels=(0.0, 8.0), brake_pedals=(0.0, 1.0), kv=0.0, ki=0.0)
        self.assertEqual(pedals.step(-4.0, 20.0, 0.05), (0.0, 0.5))
        self.assertEqual(pedals.step(-12.0, 20.0, 0.05), (0.0, 1.0))

    def test_feedback_adds_brake_when_too_slow_to_decelerate(self):
        pedals = PedalController(brake_decels=(0.0, 8.0), brake_pedals=(0.0, 1.0))
        pedals.step(-4.0, 20.0, 0.05)          # reference now 19.8 m/s
        _, brake = pedals.step(-4.0, 20.0, 0.05)  # car did not slow down
        self.assertGreater(brake, 0.5)

    def test_reference_lead_is_limited(self):
        pedals = PedalController(brake_decels=(0.0, 8.0), brake_pedals=(0.0, 1.0), ki=0.0)
        for _ in range(100):  # tyres cap braking: the car never slows
            pedals.step(-8.0, 20.0, 0.05)
        self.assertGreaterEqual(pedals.v_ref, 20.0 - pedals.max_lead - 0.4)

    def test_nonlinear_pedal_map(self):
        pedals = PedalController(brake_decels=(0.0, 2.0, 9.0), brake_pedals=(0.0, 0.05, 1.0), kv=0.0, ki=0.0)
        self.assertAlmostEqual(pedals.step(-1.0, 10.0, 0.05)[1], 0.025)
        self.assertEqual(pedals.step(-9.5, 10.0, 0.05)[1], 1.0)

    def test_throttle_for_positive_command(self):
        pedals = PedalController(brake_decels=(0.0, 8.0), brake_pedals=(0.0, 1.0), kv=0.0, ki=0.0)
        throttle, brake = pedals.step(2.0, 10.0, 0.05)
        self.assertEqual((throttle, brake), (0.5, 0.0))


class SteerTest(unittest.TestCase):
    def test_steers_back_toward_the_line(self):
        self.assertLess(lane_keeping_steer(1.0, 0.0), 0.0)   # right of the line: steer left
        self.assertGreater(lane_keeping_steer(0.0, -0.1), 0.0)  # pointing left: steer right
        self.assertEqual(lane_keeping_steer(0.0, 0.0), 0.0)
        self.assertEqual(lane_keeping_steer(100.0, 0.0), -0.25)  # limited


class GapTest(unittest.TestCase):
    def test_along_track_gap(self):
        gap = along_track_gap((0, 0, 0), (30, 1.5, 0), (2, 0, 0), 2.4, 0.2)
        self.assertAlmostEqual(gap, 27.4)


class SummaryTest(unittest.TestCase):
    def episode(self, gaps, speeds, collision=False, impact=0.0):
        return Episode(time=[0.05 * i for i in range(len(gaps))], true_gap=gaps, ego_speed=speeds,
                       accel=[0.0] * len(gaps), mode=["cruising"] * len(gaps),
                       collision=collision, impact_speed=impact)

    def test_classification(self):
        self.assertEqual(summarize(self.episode([10, 5], [5, 5], True, 5.0), 0, CONFIG)["failure_type"],
                         "collision")
        self.assertEqual(summarize(self.episode([10, 1.5], [1, 0], ), 0, CONFIG)["failure_type"],
                         "unsafe_separation")
        self.assertEqual(summarize(self.episode([10, 2.5], [1, 5], ), 0, CONFIG)["failure_type"],
                         "unsafe_ttc")
        safe = summarize(self.episode([10, 4], [1, 1]), 0, CONFIG)
        self.assertIsNone(safe["failure_type"])
        self.assertTrue(describe(safe).startswith("safe"))

    def test_simulator_episode_matches_simulator(self):
        result = simulate(SCENARIO, CONFIG)
        _, summary = simulator_episode(SCENARIO, CONFIG)
        self.assertEqual(summary["failure_type"], result.failure_type)
        self.assertAlmostEqual(summary["impact_speed_kmh"], result.trace.impact_speed * 3.6)


if __name__ == "__main__":
    unittest.main()
