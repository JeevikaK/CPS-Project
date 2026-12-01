import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from aeb_falsification.models import SimulationConfig
from aeb_falsification.search import random_search
from aeb_falsification.sensitivity import run_sensitivity, simulation_settings

SMALL = {
    "minimum_ttc": ("TTC", (0.75, 1.0)),
    "resume_distance": ("Resume", (10.0, 15.0)),
}


def outcomes(result):
    return [(r.result.failure_type, round(r.result.min_distance, 9)) for r in result.records]


class SimulationSettingsTests(unittest.TestCase):
    def test_setting_reaches_search_and_is_restored(self):
        baseline = outcomes(random_search(20, 7000))
        with simulation_settings(replace(SimulationConfig(), dt=0.1)):
            changed = outcomes(random_search(20, 7000))
        self.assertNotEqual(baseline, changed)
        self.assertEqual(baseline, outcomes(random_search(20, 7000)))


class SweepTests(unittest.TestCase):
    def test_small_sweep_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory, "s")
            rows, effects = run_sensitivity((7000, 7001), budget=10, output_dir=out,
                                            workers=1, resamples=200, sweeps=SMALL)
            self.assertEqual(len(rows), 2 * 2 * 4 * 2)
            defaults = {s: sorted((r.method, r.seed, r.failure_coverage) for r in rows
                                  if r.setting == s and r.is_default) for s in SMALL}
            self.assertEqual(defaults["minimum_ttc"], defaults["resume_distance"])
            self.assertEqual(len(effects), 2 * 2 * 2)
            for name in ("sensitivity_runs.csv", "sensitivity_summary.csv",
                         "sensitivity_effects.csv", "sensitivity.md", "sensitivity.png",
                         "settings.json"):
                self.assertTrue((out / name).is_file(), name)
            with self.assertRaises(FileExistsError):
                run_sensitivity((7000,), budget=10, output_dir=out, workers=1, sweeps=SMALL)

    def test_rejects_final_seeds_and_missing_default(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                run_sensitivity((2005,), budget=5, output_dir=Path(directory, "a"), sweeps=SMALL)
            with self.assertRaises(ValueError):
                run_sensitivity((7000,), budget=5, output_dir=Path(directory, "b"), workers=1,
                                sweeps={"dt": ("dt", (0.1,))})


if __name__ == "__main__":
    unittest.main()
