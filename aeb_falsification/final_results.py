"""One command that regenerates every final Task 2 table and plot.

Run (only after the settings freeze):
    python -m aeb_falsification.final_results

Trial run on other seeds (keeps the final seeds unused):
    python -m aeb_falsification.final_results --seed-start 9000 --seeds 2 --budgets 20 50 \\
        --skip-sensitivity --output-dir experiment_results/latest/final_trial

How it works: runs random, CMA-ES, diversity-aware and archive-guided CMA-ES on
seeds 2000-2029 at 100, 300 and 1000 simulations (runs/), then feeds those
results to the statistics script (analysis_*/), the failure-cause script
(failure_causes/) and the sensitivity sweep (sensitivity/). manifest.json
records the seeds, settings, versions and git commit used.

Overwrite rule: if the output folder already has files, the script stops.
Pick a new folder, or add --overwrite to replace them.
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from .analysis import run_analysis
from .archive import FailureArchive
from .experiment_runner import ExperimentRow, outcome
from .failure_causes import run_failure_causes
from .models import SimulationConfig
from .search.common import BOUNDS, DEFAULT_NOISE_MODE, PARAMETER_NAMES
from .sensitivity import METHODS, run_sensitivity

DEFAULT_OUTPUT_DIR = Path("experiment_results/final")
FINAL_SEEDS = tuple(range(2000, 2030))
FINAL_BUDGETS = (100, 300, 1000)
# Each statistics folder compares one archive method against all others.
REFERENCES = ("diversity_aware", "archive_cma")


def run_one(task: tuple[str, int, int]) -> tuple[dict, list[dict], list[dict]]:
    """Run one method on one seed; return its summary row, curve and failures."""
    method, seed, budget = task
    result = METHODS[method](budget, seed)
    archive = FailureArchive()
    first_failure, collisions, violations = -1, 0, 0
    curve = []
    for record in result.records:
        failed = record.result.failure_type is not None
        if failed:
            archive.record(record.result, record.scenario)
            violations += 1
            if first_failure < 0:
                first_failure = record.evaluation + 1
        collisions += record.result.collision
        curve.append({"method": method, "seed": seed, "evaluation": record.evaluation + 1,
                      "failure_coverage": archive.coverage})
    failures = [{"method": method, "seed": seed, "category": asdict(entry.signature),
                 "scenario": asdict(entry.scenario), "outcome": outcome(entry.result)}
                for entry in archive.entries()]
    best = result.best_record.result
    row = ExperimentRow(
        method=method, seed=seed, evaluations=result.evaluations,
        best_search_score=best.search_score,
        best_formal_robustness=best.metrics.overall_robustness,
        best_failure_type=best.failure_type or "safe",
        best_impact_speed=best.impact_speed,
        algorithm_archive_coverage=sum(s.failure_type != "safe" for s in result.archive_signatures),
        observed_failure_coverage=archive.coverage,
        collisions=collisions, violations=violations,
        first_failure_evaluation=first_failure,
        worst_impact_speed_kmh=max((r.result.impact_speed * 3.6 for r in result.records
                                    if r.result.collision), default=0.0),
        collision_rate=collisions / result.evaluations,
        violation_rate=violations / result.evaluations,
    )
    return asdict(row), curve, failures


def run_budget(budget: int, seeds: tuple[int, ...], folder: Path, workers: int | None) -> None:
    """Write summary.csv, coverage_curve.csv, failures.json and settings.json for one budget."""
    tasks = [(method, seed, budget) for seed in seeds for method in METHODS]
    if workers == 1:
        outputs = [run_one(task) for task in tasks]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            outputs = list(pool.map(run_one, tasks))
    folder.mkdir(parents=True, exist_ok=True)
    _write_csv([row for row, _, _ in outputs], folder / "summary.csv")
    _write_csv([point for _, curve, _ in outputs for point in curve], folder / "coverage_curve.csv")
    simulation = asdict(SimulationConfig())
    _write_json({"simulation": simulation,
                 "failures": [f for _, _, failures in outputs for f in failures]},
                folder / "failures.json")
    _write_json({"budget_per_method_per_seed": budget, "seeds": list(seeds),
                 "methods": list(METHODS), "simulation": simulation,
                 "bounds": dict(zip(PARAMETER_NAMES, BOUNDS.tolist())),
                 "noise_seed": DEFAULT_NOISE_MODE}, folder / "settings.json")


def git_state() -> dict:
    """Commit and uncommitted-change flag, so the frozen code can be identified."""
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                                    capture_output=True, text=True, check=True).stdout.strip())
        return {"commit": commit, "uncommitted_changes": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "uncommitted_changes": None}


def run_final(
    seeds: tuple[int, ...] = FINAL_SEEDS,
    budgets: tuple[int, ...] = FINAL_BUDGETS,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    overwrite: bool = False,
    workers: int | None = None,
    sensitivity: bool = True,
    resamples: int = 10_000,
) -> Path:
    output = Path(output_dir)
    if output.exists() and any(output.iterdir()) and not overwrite:
        raise FileExistsError(f"{output} is not empty; choose a new folder or pass overwrite")
    if not seeds or not budgets or min(budgets) <= 0:
        raise ValueError("need at least one seed and positive budgets")
    output.mkdir(parents=True, exist_ok=True)
    git = git_state()
    if git["uncommitted_changes"]:
        print("warning: uncommitted code changes; results will not match a commit")

    budget_folders = []
    for budget in budgets:
        folder = output / "runs" / f"budget_{budget}"
        print(f"running budget {budget} on {len(seeds)} seeds ...")
        run_budget(budget, seeds, folder, workers)
        budget_folders.append(folder)
    for reference in REFERENCES:
        run_analysis(budget_folders, output / f"analysis_{reference}", reference=reference,
                     resamples=resamples, overwrite=overwrite)
    for budget, folder in zip(budgets, budget_folders):
        run_failure_causes(folder / "failures.json", output / "failure_causes" / f"budget_{budget}",
                           overwrite=overwrite)
    if sensitivity:
        print("running sensitivity sweep ...")
        run_sensitivity(output_dir=output / "sensitivity", overwrite=overwrite,
                        workers=workers, resamples=resamples)

    _write_json({
        "seeds": list(seeds), "budgets": list(budgets), "methods": list(METHODS),
        "statistics_references": list(REFERENCES), "sensitivity_included": sensitivity,
        "simulation": asdict(SimulationConfig()), "noise_seed": DEFAULT_NOISE_MODE,
        "git": git,
        "versions": {name: version(name) for name in ("cma", "numpy", "matplotlib")},
    }, output / "manifest.json")
    return output


def _write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _write_json(data: dict, path: Path) -> None:
    path.write_text(json.dumps(data, indent=1) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seed-start", type=int, default=FINAL_SEEDS[0])
    parser.add_argument("--seeds", type=int, default=len(FINAL_SEEDS), help="number of seeds")
    parser.add_argument("--budgets", type=int, nargs="+", default=list(FINAL_BUDGETS))
    parser.add_argument("--workers", type=int, default=None, help="parallel processes")
    parser.add_argument("--skip-sensitivity", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--overwrite", action="store_true",
                        help="allow writing into a non-empty output folder")
    args = parser.parse_args()
    seeds = tuple(range(args.seed_start, args.seed_start + args.seeds))
    output = run_final(seeds, tuple(args.budgets), args.output_dir, args.overwrite,
                       args.workers, not args.skip_sensitivity)
    print(f"all final tables and plots written to {output}")


if __name__ == "__main__":
    main()
