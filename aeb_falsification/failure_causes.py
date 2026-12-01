"""Find what caused each saved failure (friction, sensor delay, sensor noise).

Run:
    python -m aeb_falsification.failure_causes <failures.json> --output-dir <new folder>

Example:
    python -m aeb_falsification.failure_causes experiment_results/archive_guided/failures.json \\
        --output-dir experiment_results/latest/failure_causes

How it works: each saved failure is re-simulated with one condition removed at
a time (delay -> 0 s, noise -> 0, friction -> 1.0), then with all three removed.
If exactly one removal makes the run safe, that condition is the cause. If
removing friction or delay each works on its own, the cause is "friction +
delay". Any other mix (or only removing all three works) is "other
combination". If it still fails with ideal conditions, the cause is the
controller itself. Writes per-failure and summary tables (.csv) and plots (.png).

Note: failures.json holds one representative failure per archive category per
run, so shares are over distinct failure categories, not over all failing runs.

Overwrite rule: if the output folder already has files, the script stops.
Pick a new folder, or add --overwrite to replace them.
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .analysis import method_order, method_style  # noqa: E402
from .models import Scenario, SimulationConfig  # noqa: E402
from .simulator import simulate  # noqa: E402

DEFAULT_OUTPUT_DIR = Path("experiment_results/latest/failure_causes")

# Condition name -> (is it present?, scenario with it removed)
CONDITIONS = {
    "low_friction": (lambda s: s.road_friction < 1.0, lambda s: replace(s, road_friction=1.0)),
    "sensor_delay": (lambda s: s.sensor_delay > 0.0, lambda s: replace(s, sensor_delay=0.0)),
    "sensor_noise": (lambda s: s.sensor_noise_std > 0.0, lambda s: replace(s, sensor_noise_std=0.0)),
}

# Fixed cause order, labels and colors (validated categorical palette; gray =
# controller, the "no external condition" case).
CAUSES: dict[str, tuple[str, str]] = {
    "low_friction": ("Low friction (under-braking)", "#257de0"),
    "sensor_delay": ("Sensor delay (late braking)", "#f47230"),
    "sensor_noise": ("Sensor noise (missed detection)", "#00b894"),
    "friction_and_delay": ("Friction + delay (either fix works)", "#6a4ce2"),
    "other_combination": ("Other combination", "#f2a600"),
    "controller": ("Controller limitation", "#8a8a8a"),
}


@dataclass(frozen=True)
class CauseRecord:
    method: str
    seed: int
    failure_type: str
    severity_bin: int
    cause: str
    fixed_without_low_friction: bool
    fixed_without_sensor_delay: bool
    fixed_without_sensor_noise: bool
    fixed_without_all: bool
    replay_matches: bool
    ego_speed: float
    pedestrian_distance: float
    pedestrian_speed: float
    road_friction: float
    sensor_delay: float
    sensor_noise_std: float
    impact_speed_kmh: float


def classify_cause(scenario: Scenario, config: SimulationConfig) -> tuple[str, dict[str, bool], bool]:
    """Return ``(cause, fixed_by_single_removal, fixed_by_removing_all)``."""
    fixed: dict[str, bool] = {}
    ideal = scenario
    for name, (present, remove) in CONDITIONS.items():
        fixed[name] = present(scenario) and simulate(remove(scenario), config).failure_type is None
        ideal = remove(ideal)
    fixed_all = simulate(ideal, config).failure_type is None
    single = [name for name, works in fixed.items() if works]
    if len(single) == 1:
        cause = single[0]
    elif single == ["low_friction", "sensor_delay"]:
        cause = "friction_and_delay"
    elif single or fixed_all:
        cause = "other_combination"
    else:
        cause = "controller"
    return cause, fixed, fixed_all


def analyse_failures(failures_path: str | Path) -> list[CauseRecord]:
    data = json.loads(Path(failures_path).read_text())
    config = SimulationConfig(**data["simulation"])
    records = []
    for saved in data["failures"]:
        scenario = Scenario(**saved["scenario"])
        original = simulate(scenario, config)
        cause, fixed, fixed_all = classify_cause(scenario, config)
        records.append(CauseRecord(
            method=saved["method"],
            seed=int(saved["seed"]),
            failure_type=saved["category"]["failure_type"],
            severity_bin=int(saved["category"]["severity_bin"]),
            cause=cause,
            fixed_without_low_friction=fixed["low_friction"],
            fixed_without_sensor_delay=fixed["sensor_delay"],
            fixed_without_sensor_noise=fixed["sensor_noise"],
            fixed_without_all=fixed_all,
            replay_matches=original.failure_type == saved["outcome"]["failure_type"],
            impact_speed_kmh=original.impact_speed * 3.6,
            **{k: v for k, v in asdict(scenario).items() if k != "seed"},
        ))
    return records


def summarize(records: list[CauseRecord]) -> list[dict]:
    """Counts and shares of each cause, per method and failure type and overall."""
    rows = []
    groups = [("all", "all", records)]
    for method in method_order({r.method for r in records}):
        groups.append((method, "all", [r for r in records if r.method == method]))
    for failure_type in sorted({r.failure_type for r in records}):
        groups.append(("all", failure_type, [r for r in records if r.failure_type == failure_type]))
    for method, failure_type, group in groups:
        for cause in CAUSES:
            count = sum(r.cause == cause for r in group)
            rows.append(dict(method=method, failure_type=failure_type, cause=cause,
                             count=count, total=len(group),
                             share=count / len(group) if group else 0.0))
    return rows


def plot_breakdown(records: list[CauseRecord], path: Path) -> None:
    """100% stacked bars: cause shares per method and per failure type."""
    methods = method_order({r.method for r in records})
    types = sorted({r.failure_type for r in records})
    bars = [("All methods", records)]
    bars += [(method_style(m, methods)[0], [r for r in records if r.method == m]) for m in methods]
    bars += [(t.replace("_", " ").capitalize().replace("ttc", "TTC"),
              [r for r in records if r.failure_type == t]) for t in types]
    fig, axis = plt.subplots(figsize=(9, 0.55 * len(bars) + 1.8))
    y = np.arange(len(bars))[::-1]
    left = np.zeros(len(bars))
    for cause, (label, color) in CAUSES.items():
        shares = np.array([np.mean([r.cause == cause for r in group]) if group else 0 for _, group in bars])
        axis.barh(y, shares, left=left, color=color, height=0.62, label=label,
                  edgecolor="white", linewidth=2)
        for yi, li, share in zip(y, left, shares):
            if share >= 0.07:
                axis.text(li + share / 2, yi, f"{share:.0%}", ha="center", va="center",
                          color="#0b0b0b" if color == "#f2a600" else "white",
                          fontsize=9, weight="bold")
        left += shares
    axis.set_yticks(y, [f"{name}  (n={len(group)})" for name, group in bars])
    axis.axhline(y[len(methods)] - 0.5, color="#bbbbbb", linewidth=1)
    axis.set_xlim(0, 1)
    axis.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False, fontsize=9)
    axis.set_title("What caused each failure category (counterfactual re-simulation)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def plot_unsafe_region(records: list[CauseRecord], path: Path) -> None:
    """Where failures sit in the scenario space, colored by cause."""
    panels = (
        ("ego_speed", "Ego speed (m/s)", "pedestrian_distance", "Initial gap (m)"),
        ("road_friction", "Road friction", "sensor_delay", "Sensor delay (s)"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for axis, (x, xlabel, y, ylabel) in zip(axes, panels):
        for cause, (label, color) in CAUSES.items():
            group = [r for r in records if r.cause == cause]
            if group:
                axis.scatter([getattr(r, x) for r in group], [getattr(r, y) for r in group],
                             s=22, color=color, label=f"{label} ({len(group)})",
                             edgecolors="white", linewidths=0.6, alpha=0.9)
        axis.set_xlabel(xlabel)
        axis.set_ylabel(ylabel)
        axis.grid(alpha=0.2)
        axis.spines[["top", "right"]].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, fontsize=9)
    fig.text(0.5, 0.01, "Each dot = one saved failure category. Initial gap starts at the smallest "
             "distance an ideal brake could handle.", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    fig.savefig(path, dpi=180)
    plt.close(fig)


def write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_failure_causes(
    failures_path: str | Path,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    overwrite: bool = False,
) -> list[CauseRecord]:
    output = Path(output_dir)
    if output.exists() and any(output.iterdir()) and not overwrite:
        raise FileExistsError(f"{output} is not empty; choose a new folder or pass overwrite")
    records = analyse_failures(failures_path)
    if not records:
        raise ValueError("no failures in file")
    output.mkdir(parents=True, exist_ok=True)
    write_csv([asdict(r) for r in records], output / "failure_causes.csv")
    write_csv(summarize(records), output / "cause_summary.csv")
    plot_breakdown(records, output / "cause_breakdown.png")
    plot_unsafe_region(records, output / "unsafe_region.png")
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("failures", type=Path, help="failures.json from experiment_runner")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--overwrite", action="store_true",
                        help="allow writing into a non-empty output folder")
    args = parser.parse_args()
    records = run_failure_causes(args.failures, args.output_dir, args.overwrite)
    mismatches = sum(not r.replay_matches for r in records)
    print(f"classified {len(records)} failures into {args.output_dir} ({mismatches} replay mismatches)")
    for cause, (label, _) in CAUSES.items():
        count = sum(r.cause == cause for r in records)
        print(f"  {label}: {count} ({count / len(records):.0%})")


if __name__ == "__main__":
    main()
