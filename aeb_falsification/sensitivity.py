"""Sensitivity of the results to the TTC limit, resume distance and time step.

Run:
    python -m aeb_falsification.sensitivity --output-dir <new folder>

Example (quick check):
    python -m aeb_falsification.sensitivity --seeds 3 --output-dir experiment_results/latest/sensitivity

How it works: changes one setting at a time (others stay at their defaults),
reruns the four methods on the same seeds, and records failure categories,
worst impact, violations and collisions. It also reports, per setting, how much
the archive methods gain over their non-archive counterparts (paired by seed),
to show whether the conclusions hold when the settings change. The search code
is not edited; the setting is swapped in only while each run executes.

Seeds 7000+ are used so the final seeds (2000-2029) stay unused.

Overwrite rule: if the output folder already has files, the script stops.
Pick a new folder, or add --overwrite to replace them.
"""

from __future__ import annotations

import argparse
import csv
import importlib
import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from functools import partial
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .analysis import bootstrap_mean_ci, method_order, method_style  # noqa: E402
from .archive import FailureArchive  # noqa: E402
from .models import SimulationConfig  # noqa: E402
from .search import (  # noqa: E402
    archive_guided_cma_search,
    common,
    cma_es,
    diversity_aware_search,
    diversity_search,
    random_search,
    robustness_guided_search,
)

# The package exports a function with the same name, so load the module itself.
random_search_module = importlib.import_module("aeb_falsification.search.random_search")

DEFAULT_OUTPUT_DIR = Path("experiment_results/latest/sensitivity")
DEFAULT_SEED_START = 7000

# Setting -> (label, values). Each list includes the default.
SWEEPS: dict[str, tuple[str, tuple[float, ...]]] = {
    "minimum_ttc": ("TTC safety limit (s)", (0.5, 0.75, 1.0, 1.25, 1.5)),
    "resume_distance": ("Brake resume distance (m)", (5.0, 7.5, 10.0, 15.0, 20.0)),
    "dt": ("Time step (s)", (0.01, 0.025, 0.05, 0.1)),
}

METHODS = {
    "random": random_search,
    "robustness_guided": robustness_guided_search,
    "diversity_aware": diversity_aware_search,
    "archive_cma": archive_guided_cma_search,
}
METHOD_LABELS = {"archive_cma": "Archive-guided CMA-ES"}

# Archive effect = archive method minus its non-archive counterpart, same seed.
EFFECTS = (
    ("diversity_aware", "random", "Diversity-aware − random"),
    ("archive_cma", "robustness_guided", "Archive-guided CMA-ES − CMA-ES"),
)

METRICS = ("failure_coverage", "worst_impact_kmh", "violations", "collisions")


@dataclass(frozen=True)
class SensitivityRow:
    setting: str
    value: float
    is_default: bool
    method: str
    seed: int
    budget: int
    failure_coverage: int
    worst_impact_kmh: float
    violations: int
    collisions: int


@contextmanager
def simulation_settings(config: SimulationConfig):
    """Make every search use ``config`` instead of the default settings.

    The search modules call ``simulate(scenario)`` and
    ``minimum_avoidable_distance(...)`` without a config, so both are swapped
    for versions bound to ``config`` and restored afterwards.
    """
    targets = [(module, "simulate") for module in (random_search_module, diversity_search, cma_es)]
    targets.append((common, "minimum_avoidable_distance"))
    originals = [(module, name, getattr(module, name)) for module, name in targets]
    try:
        for module, name, original in originals:
            setattr(module, name, partial(original, config=config))
        yield
    finally:
        for module, name, original in originals:
            setattr(module, name, original)


def run_one(task: tuple[str, float, str, int, int]) -> SensitivityRow:
    setting, value, method, seed, budget = task
    default = getattr(SimulationConfig(), setting)
    config = replace(SimulationConfig(), **{setting: value})
    with simulation_settings(config):
        result = METHODS[method](budget, seed)
    archive = FailureArchive()
    for record in result.records:
        if record.result.failure_type is not None:
            archive.record(record.result, record.scenario)
    failing = [r.result for r in result.records if r.result.failure_type is not None]
    return SensitivityRow(
        setting=setting, value=value, is_default=value == default, method=method,
        seed=seed, budget=budget, failure_coverage=archive.coverage,
        worst_impact_kmh=max((r.impact_speed * 3.6 for r in failing if r.collision), default=0.0),
        violations=len(failing), collisions=sum(r.collision for r in failing),
    )


def run_sweep(seeds: tuple[int, ...], budget: int, workers: int | None = None,
              sweeps: dict = SWEEPS) -> list[SensitivityRow]:
    # The default configuration is identical in every sweep: simulate it once.
    defaults = SimulationConfig()
    for setting, (_, values) in sweeps.items():
        if getattr(defaults, setting) not in values:
            raise ValueError(f"{setting} values must include the default")
    first = next(iter(sweeps))
    tasks = [(setting, value, method, seed, budget)
             for setting, (_, values) in sweeps.items() for value in values
             if setting == first or value != getattr(defaults, setting)
             for method in METHODS for seed in seeds]
    if workers == 1:
        rows = [run_one(task) for task in tasks]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(run_one, tasks, chunksize=4))
    default_rows = [r for r in rows if r.setting == first and r.is_default]
    for setting, (_, values) in sweeps.items():
        default = getattr(defaults, setting)
        if setting != first and default in values:
            rows += [replace(r, setting=setting, value=default) for r in default_rows]
    return rows


def summarize(rows: list[SensitivityRow], resamples: int, seed: int) -> tuple[list[dict], list[dict]]:
    rng = np.random.default_rng(seed)
    means, effects = [], []
    keys = sorted({(r.setting, r.value) for r in rows}, key=lambda k: (list(SWEEPS).index(k[0]), k[1]))
    for setting, value in keys:
        group = [r for r in rows if r.setting == setting and r.value == value]
        for method in method_order({r.method for r in group}):
            runs = [r for r in group if r.method == method]
            for metric in METRICS:
                values = np.array([getattr(r, metric) for r in runs], dtype=float)
                low, high = bootstrap_mean_ci(values, resamples, rng)
                means.append(dict(setting=setting, value=value, is_default=runs[0].is_default,
                                  method=method, metric=metric, n=len(values),
                                  mean=float(values.mean()), ci_low=low, ci_high=high))
        by = {(r.method, r.seed): r for r in group}
        for archive_method, baseline, label in EFFECTS:
            seeds = sorted(s for m, s in by if m == archive_method and (baseline, s) in by)
            diffs = np.array([by[(archive_method, s)].failure_coverage
                              - by[(baseline, s)].failure_coverage for s in seeds], dtype=float)
            if diffs.size == 0:
                continue
            low, high = bootstrap_mean_ci(diffs, resamples, rng)
            effects.append(dict(setting=setting, value=value, is_default=group[0].is_default,
                                comparison=f"{archive_method} - {baseline}", n=diffs.size,
                                mean_difference=float(diffs.mean()), ci_low=low, ci_high=high,
                                holds=bool(low > 0)))
    return means, effects


def label_of(method: str, order: list[str]) -> str:
    return METHOD_LABELS.get(method) or method_style(method, order)[0]


def plot(means: list[dict], effects: list[dict], path: Path) -> None:
    settings = [s for s in SWEEPS if any(m["setting"] == s for m in means)]
    methods = method_order({m["method"] for m in means})
    fig, axes = plt.subplots(2, len(settings), figsize=(4.8 * len(settings), 8), squeeze=False)
    for column, setting in enumerate(settings):
        label = SWEEPS[setting][0]
        default = getattr(SimulationConfig(), setting)
        top, bottom = axes[0, column], axes[1, column]
        for method in methods:
            _, color, marker = method_style(method, methods)
            pts = sorted((m["value"], m["mean"], m["ci_low"], m["ci_high"]) for m in means
                         if m["setting"] == setting and m["method"] == method
                         and m["metric"] == "failure_coverage")
            x, y, lo, hi = map(np.array, zip(*pts))
            top.plot(x, y, color=color, marker=marker, markersize=6, linewidth=2,
                     label=label_of(method, methods), markeredgecolor="white")
            top.fill_between(x, lo, hi, color=color, alpha=0.12, linewidth=0)
        for (archive_method, baseline, text), color in zip(EFFECTS, ("#36945d", "#6a4ce2")):
            pts = sorted((e["value"], e["mean_difference"], e["ci_low"], e["ci_high"]) for e in effects
                         if e["setting"] == setting and e["comparison"] == f"{archive_method} - {baseline}")
            if not pts:
                continue
            x, y, lo, hi = map(np.array, zip(*pts))
            bottom.errorbar(x, y, yerr=[y - lo, hi - y], color=color, marker="o", markersize=6,
                            linewidth=2, capsize=4, label=text, markeredgecolor="white")
        bottom.axhline(0, color="#555555", linewidth=1)
        for axis in (top, bottom):
            axis.axvline(default, color="#999999", linestyle="--", linewidth=1)
            axis.set_xlabel(label)
            axis.grid(alpha=0.2)
            axis.spines[["top", "right"]].set_visible(False)
        top.set_title(label, fontsize=11)
        if column == 0:
            top.set_ylabel("Distinct failure categories (mean)")
            bottom.set_ylabel("Archive gain in categories (paired)")
    n = max(m["n"] for m in means)
    fig.text(0.5, 0.01, f"One setting changed at a time; dashed line = default. Bands/bars = 95% "
             f"bootstrap CI over {n} seeds. Bottom: above 0 = the archive helps.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95), h_pad=7)
    # Each legend sits directly above the row it describes.
    for row in (0, 1):
        handles, labels = axes[row, 0].get_legend_handles_labels()
        top_of_row = max(axis.get_tightbbox(fig.canvas.get_renderer()).transformed(
            fig.transFigure.inverted()).y1 for axis in axes[row])
        fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, top_of_row),
                   ncol=len(labels), frameon=False)
    fig.savefig(path, dpi=180)
    plt.close(fig)


def markdown(effects: list[dict], means: list[dict]) -> str:
    lines = ["# Sensitivity of the archive gain", "",
             "Mean paired difference in distinct failure categories [95% bootstrap CI].",
             "\"Holds\" = the CI is above zero. One setting changed at a time.", "",
             "| Setting | Value | " + " | ".join(text for _, _, text in EFFECTS) + " |",
             "|---|---:|" + "---|" * len(EFFECTS)]
    for setting, value in sorted({(e["setting"], e["value"]) for e in effects},
                                 key=lambda k: (list(SWEEPS).index(k[0]), k[1])):
        cells = []
        for archive_method, baseline, _ in EFFECTS:
            e = next((e for e in effects if e["setting"] == setting and e["value"] == value
                      and e["comparison"] == f"{archive_method} - {baseline}"), None)
            cells.append("—" if e is None else
                         f"{e['mean_difference']:+.1f} [{e['ci_low']:+.1f}, {e['ci_high']:+.1f}]"
                         + (" holds" if e["holds"] else ""))
        default = " (default)" if value == getattr(SimulationConfig(), setting) else ""
        lines.append(f"| {SWEEPS[setting][0]} | {value:g}{default} | " + " | ".join(cells) + " |")
    held = sum(e["holds"] for e in effects)
    lines += ["", f"The gain holds in {held} of {len(effects)} setting/comparison pairs.", ""]
    return "\n".join(lines)


def write_csv(items: list[dict], path: Path) -> None:
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(items[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(items)


def run_sensitivity(
    seeds: tuple[int, ...] = tuple(range(DEFAULT_SEED_START, DEFAULT_SEED_START + 30)),
    budget: int = 100,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    overwrite: bool = False,
    workers: int | None = None,
    resamples: int = 10_000,
    sweeps: dict = SWEEPS,
) -> tuple[list[SensitivityRow], list[dict]]:
    output = Path(output_dir)
    if output.exists() and any(output.iterdir()) and not overwrite:
        raise FileExistsError(f"{output} is not empty; choose a new folder or pass overwrite")
    if set(seeds) & set(range(2000, 2030)):
        raise ValueError("seeds 2000-2029 are reserved for the final evaluation")
    rows = run_sweep(seeds, budget, workers, sweeps)
    means, effects = summarize(rows, resamples, seed=0)
    output.mkdir(parents=True, exist_ok=True)
    write_csv([asdict(r) for r in rows], output / "sensitivity_runs.csv")
    write_csv(means, output / "sensitivity_summary.csv")
    write_csv(effects, output / "sensitivity_effects.csv")
    (output / "sensitivity.md").write_text(markdown(effects, means))
    plot(means, effects, output / "sensitivity.png")
    (output / "settings.json").write_text(json.dumps({
        "seeds": list(seeds), "budget": budget, "methods": list(METHODS),
        "sweeps": {k: list(v[1]) for k, v in sweeps.items()},
        "defaults": asdict(SimulationConfig()), "bootstrap_resamples": resamples,
        "versions": {name: version(name) for name in ("cma", "numpy", "matplotlib")},
    }, indent=1) + "\n")
    return rows, effects


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seeds", type=int, default=30, help="number of seeds")
    parser.add_argument("--seed-start", type=int, default=DEFAULT_SEED_START)
    parser.add_argument("--budget", type=int, default=100, help="simulations per run")
    parser.add_argument("--workers", type=int, default=None, help="parallel processes")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--overwrite", action="store_true",
                        help="allow writing into a non-empty output folder")
    args = parser.parse_args()
    seeds = tuple(range(args.seed_start, args.seed_start + args.seeds))
    rows, effects = run_sensitivity(seeds, args.budget, args.output_dir, args.overwrite, args.workers)
    print(f"wrote {len(rows)} runs to {args.output_dir}")
    print(f"archive gain holds in {sum(e['holds'] for e in effects)} of {len(effects)} cases")


if __name__ == "__main__":
    main()
