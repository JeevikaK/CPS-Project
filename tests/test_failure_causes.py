import csv
import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from aeb_falsification.experiment_runner import outcome
from aeb_falsification.failure_causes import classify_cause, run_failure_causes
from aeb_falsification.models import Scenario, SimulationConfig
from aeb_falsification.simulator import simulate

CASES = {
    "low_friction": Scenario(15.644, 53.68, 0.082, 0.361, 0.407, 0.913, 1),
    "sensor_delay": Scenario(17.915, 27.492, 0.186, 0.976, 0.377, 0.338, 1),
    "friction_and_delay": Scenario(10.75, 59.73, 1.391, 0.477, 0.486, 0.671, 1),
    "other_combination": Scenario(20.0, 31.917, 0.108, 0.887, 0.313, 0.388, 1),
    # Too close for any brake: still fails with ideal conditions.
    "controller": Scenario(20.0, 5.0, 0.0, 1.0, 0.0, 0.0, 1),
}


class ClassifyCauseTests(unittest.TestCase):
    def test_each_cause(self):
        config = SimulationConfig()
        for expected, scenario in CASES.items():
            with self.subTest(expected):
                self.assertIsNotNone(simulate(scenario, config).failure_type)
                cause, fixed, fixed_all = classify_cause(scenario, config)
                self.assertEqual(cause, expected)
                if expected == "controller":
                    self.assertFalse(fixed_all)
                    self.assertFalse(any(fixed.values()))

    def test_absent_condition_is_never_credited(self):
        _, fixed, _ = classify_cause(CASES["controller"], SimulationConfig())
        self.assertEqual(set(fixed), {"low_friction", "sensor_delay", "sensor_noise"})
        self.assertFalse(fixed["low_friction"])  # friction is already 1.0


class PipelineTests(unittest.TestCase):
    def test_outputs_and_overwrite_rule(self):
        config = SimulationConfig()
        failures = []
        for index, (name, scenario) in enumerate(CASES.items()):
            result = simulate(scenario, config)
            failures.append({
                "method": "random" if index % 2 else "diversity_aware", "seed": index,
                "category": {"failure_type": result.failure_type, "severity_bin": 0,
                             "friction_bin": "x", "sensor_bin": "y"},
                "scenario": asdict(scenario), "outcome": outcome(result),
            })
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "failures.json"
            path.write_text(json.dumps({"simulation": asdict(config), "failures": failures}))
            records = run_failure_causes(path, root / "out")
            self.assertEqual([r.cause for r in records], list(CASES))
            self.assertTrue(all(r.replay_matches for r in records))
            for name in ("failure_causes.csv", "cause_summary.csv",
                         "cause_breakdown.png", "unsafe_region.png"):
                self.assertTrue((root / "out" / name).is_file(), name)
            with (root / "out" / "cause_summary.csv").open() as stream:
                overall = [r for r in csv.DictReader(stream)
                           if r["method"] == "all" and r["failure_type"] == "all"]
            self.assertEqual(sum(int(r["count"]) for r in overall), len(CASES))
            with self.assertRaises(FileExistsError):
                run_failure_causes(path, root / "out")
            run_failure_causes(path, root / "out", overwrite=True)


if __name__ == "__main__":
    unittest.main()
