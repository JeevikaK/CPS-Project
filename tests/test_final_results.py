import csv
import json
import tempfile
import unittest
from pathlib import Path

from aeb_falsification.experiment_runner import run_experiment
from aeb_falsification.final_results import run_final


class FinalResultsTests(unittest.TestCase):
    def test_one_command_writes_everything(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory, "final")
            run_final(seeds=(9000, 9001), budgets=(8, 12), output_dir=out,
                      workers=1, sensitivity=False, resamples=200)
            expected = [
                "manifest.json",
                "runs/budget_8/summary.csv", "runs/budget_12/failures.json",
                "runs/budget_12/coverage_curve.csv",
                "analysis_diversity_aware/results_table.md",
                "analysis_archive_cma/paired_tests.csv",
                "failure_causes/budget_8/cause_summary.csv",
                "failure_causes/budget_12/cause_breakdown.png",
            ]
            for name in expected:
                self.assertTrue((out / name).is_file(), name)
            with (out / "runs/budget_8/summary.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 2 * 4)
            self.assertEqual({r["method"] for r in rows},
                             {"random", "robustness_guided", "diversity_aware", "archive_cma"})
            manifest = json.loads((out / "manifest.json").read_text())
            self.assertEqual(manifest["budgets"], [8, 12])
            self.assertIn("commit", manifest["git"])
            with self.assertRaises(FileExistsError):
                run_final(seeds=(9000,), budgets=(8,), output_dir=out, workers=1, sensitivity=False)

    def test_rows_match_team_runner(self):
        with tempfile.TemporaryDirectory() as directory:
            run_experiment(budget=10, seeds=(9000,), output_dir=Path(directory, "ref"))
            run_final(seeds=(9000,), budgets=(10,), output_dir=Path(directory, "mine"),
                      workers=1, sensitivity=False, resamples=200)
            read = lambda p: {r["method"]: r for r in csv.DictReader(p.open())}
            ref = read(Path(directory, "ref/summary.csv"))
            mine = read(Path(directory, "mine/runs/budget_10/summary.csv"))
            for method, row in ref.items():
                self.assertEqual(row, mine[method], method)


if __name__ == "__main__":
    unittest.main()
