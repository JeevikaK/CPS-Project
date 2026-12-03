import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from aeb_falsification.experiment_runner import outcome
from aeb_falsification.failure_causes import CONDITIONS
from aeb_falsification.models import Scenario, SimulationConfig
from aeb_falsification.simulator import simulate
from aeb_falsification.validation_demo import (
    FAILURE_BUCKETS,
    SAFE_GROUPS,
    braking_check,
    check_agrees,
    conditions_to_remove,
    run_validation_demo,
    select_failures,
    select_safe_cases,
)

# Same scenarios as test_failure_causes: one per cause.
FAILURES = {
    "low_friction": Scenario(15.644, 53.68, 0.082, 0.361, 0.407, 0.913, 1),
    "sensor_delay": Scenario(17.915, 27.492, 0.186, 0.976, 0.377, 0.338, 1),
    "friction_and_delay": Scenario(10.75, 59.73, 1.391, 0.477, 0.486, 0.671, 1),
    "other_combination": Scenario(20.0, 31.917, 0.108, 0.887, 0.313, 0.388, 1),
}


def failures_file(directory: Path, config: SimulationConfig) -> Path:
    saved = []
    for scenario in FAILURES.values():
        result = simulate(scenario, config)
        saved.append({"method": "test", "seed": 1, "scenario": asdict(scenario),
                      "outcome": outcome(result),
                      "category": {"failure_type": result.failure_type}})
    path = directory / "failures.json"
    path.write_text(json.dumps({"simulation": asdict(config), "failures": saved}))
    return path


class BrakingCheckTests(unittest.TestCase):
    def test_matches_closed_form_for_standing_pedestrian(self):
        config = SimulationConfig()
        # Ideal sensing, dry road: emergency braking at 8 m/s^2 from its first sample.
        scenario = Scenario(20.0, 40.0, 0.0, 1.0, 0.0, 0.0, 1)
        result = simulate(scenario, config)
        check = braking_check(result, scenario, config)
        expected = check["true_gap"] - check["closing_speed"] ** 2 / (2 * 8.0)
        self.assertAlmostEqual(check["deceleration"], 8.0)
        self.assertAlmostEqual(check["predicted_closest_gap"], expected)
        self.assertTrue(check_agrees(check))

    def test_predicts_collision_speed(self):
        config = SimulationConfig()
        scenario = FAILURES["low_friction"]
        result = simulate(scenario, config)
        self.assertTrue(result.collision)
        check = braking_check(result, scenario, config)
        self.assertTrue(check["predicted_collision"])
        self.assertAlmostEqual(check["predicted_impact_speed_kmh"], result.impact_speed * 3.6, places=3)
        self.assertTrue(check_agrees(check))

    def test_no_emergency_braking(self):
        config = SimulationConfig()
        scenario = Scenario(10.0, 80.0, 2.0, 1.0, 0.0, 0.0, 1)  # gap never closes enough
        result = simulate(scenario, config)
        self.assertIsNone(braking_check(result, scenario, config))
        self.assertIsNone(check_agrees(None))

    def test_conditions_to_remove(self):
        none_fixed = dict.fromkeys(CONDITIONS, False)
        self.assertEqual(conditions_to_remove("friction_and_delay", none_fixed), ("low_friction",))
        self.assertEqual(conditions_to_remove("sensor_noise", none_fixed), ("sensor_noise",))
        self.assertEqual(conditions_to_remove("other_combination", none_fixed), tuple(CONDITIONS))
        self.assertEqual(conditions_to_remove("other_combination", {**none_fixed, "sensor_noise": True}),
                         ("sensor_noise",))


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.config = SimulationConfig()
        self.temp = tempfile.TemporaryDirectory()
        self.path = failures_file(Path(self.temp.name), self.config)

    def tearDown(self):
        self.temp.cleanup()

    def test_one_failure_per_bucket_and_each_is_validated(self):
        data = json.loads(self.path.read_text())
        cases = select_failures(data, self.config)
        self.assertEqual(sorted(c.cause for c in cases), sorted(FAILURES))
        buckets = [(c.result.failure_type, c.cause) for c in cases]
        self.assertEqual(len(set(buckets)), len(buckets))
        for case in cases:
            with self.subTest(case.cause):
                self.assertTrue(case.replay_matches)
                self.assertIsNotNone(case.result.failure_type)
                self.assertIsNone(case.counterfactual_result.failure_type)
        self.assertEqual(len(select_failures(data, self.config, max_failures=2)), 2)

    def test_bucket_order_is_kept(self):
        data = json.loads(self.path.read_text())
        order = [FAILURE_BUCKETS.index(b) if b in FAILURE_BUCKETS else FAILURE_BUCKETS.index((None, b[1]))
                 for b in ((c.result.failure_type, c.cause) for c in select_failures(data, self.config))]
        self.assertEqual(order, sorted(order))

    def test_safe_cases_are_safe_and_in_their_group(self):
        cases = select_safe_cases(self.config, range(9000, 9300))
        self.assertTrue(cases)
        groups = {key: matches for key, _, matches in SAFE_GROUPS}
        for case in cases:
            self.assertIsNone(case.result.failure_type)
            self.assertIsNone(case.counterfactual_result.failure_type)
            self.assertTrue(any(matches(case.scenario) for matches in groups.values()))

    def test_writes_outputs_and_refuses_to_overwrite(self):
        output = Path(self.temp.name) / "demo"
        records = run_validation_demo(self.path, output, safe_seeds=range(9000, 9100),
                                      video="demo.gif", fps=2, dpi=20, intro_seconds=0.5,
                                      tail_seconds=0.0, stride=100)
        for name in ("cases.json", "cases.md", "demo.gif"):
            self.assertTrue((output / name).exists(), name)
        saved = json.loads((output / "cases.json").read_text())
        self.assertEqual(len(saved["cases"]), len(records))
        for record in records:
            self.assertTrue((output / f"case_{record['case_id']}.png").exists())
            self.assertIn(record["hand_check_agrees"], (True, None))
        with self.assertRaises(FileExistsError):
            run_validation_demo(self.path, output, video=None)


if __name__ == "__main__":
    unittest.main()
