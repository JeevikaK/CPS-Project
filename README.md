# CPS Project: Diversity-Aware AEB Falsification

This repository contains a dependency-light prototype for testing an autonomous emergency braking (AEB) system. It compares four methods: random testing, severity-aware CMA-ES, archive mutation search, and archive-guided CMA-ES.

## Latest corrected results

The final comparison has been rerun with the corrected CMA-ES stall rule:
**168,000 search simulations**, using 30 seeds (2000–2029), four methods, and
budgets of 100, 300 and 1,000 simulations per run. Ablations at budgets 100 and
300 and the TTC/resume-distance/time-step sensitivity sweep were also regenerated.

At budget 1,000 (means over 30 runs):

| Method | Distinct failure categories | Worst ego impact speed (km/h) |
|---|---:|---:|
| Random | 29.1 | 42.6 |
| CMA-ES | 23.3 | 47.6 |
| Archive mutation | **33.2** | 46.4 |
| Archive-guided CMA-ES | 26.4 | 47.4 |

Archive mutation finds the widest mean category coverage; CMA-ES finds the most
severe collisions on average. These are separate objectives. Categories combine
outcomes, severity bins, and operating regions; they are not proven causal modes.
Evaluation seeds were reused for the documented restart correction.

![Corrected results overview](experiment_results/final/overview.png)

- [Experiments and results report](report/experiments_results.md)
- [Method section](report/method.md)
- [Final data, confidence intervals and paired comparisons](experiment_results/final/)
- [Ablation: budget 100 and both noise modes](experiment_results/ablation/results.md)
- [Ablation: budget 300](experiment_results/ablation_300/results.md)
- [Sensitivity analysis](experiment_results/final/sensitivity/sensitivity.md)

Validation: **83 automated tests pass**. All **7,492 saved final failures** were
replayed with zero mismatches; counts are recorded in
[replay_verification.json](experiment_results/final/replay_verification.json).
The [manifest](experiment_results/final/manifest.json) records algorithm commit
`bbb73d2`, run settings, and numerical-library versions. Exact CMA-ES search paths
can vary across platforms or numerical backends.

## Watch the simulation

This is a one-dimensional longitudinal point-object model. Blue is the vehicle;
red is the pedestrian. The replay uses actual simulated positions and shows a
safe encounter and a saved collision. Marker sizes are illustrative; states are
held fixed after contact, rather than modelling crash dynamics.

![Safe encounter and collision replay](experiment_results/final/replay.gif)

Recreate the replay and overview from the saved data:

```bash
python -m aeb_falsification.visual_replay --failures experiment_results/final/runs/budget_100/failures.json --output experiment_results/final/replay.gif
python scripts/render_overview.py
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

From the repository root:

```bash
python3 -m aeb_falsification --scenario aeb_falsification/example_scenario.json
python3 -m unittest discover -s tests -v
python3 -m aeb_falsification.diversity_demo
python3 -m aeb_falsification.experiment_runner --budget 100 --seeds 10
python3 -m aeb_falsification.ablation   # archive ablation (same CMA-ES with/without archive)
python3 -m aeb_falsification.analysis experiment_results/archive_guided --output-dir experiment_results/latest/analysis
python3 -m aeb_falsification.failure_causes experiment_results/archive_guided/failures.json --output-dir experiment_results/latest/failure_causes
python3 -m aeb_falsification.sensitivity --output-dir experiment_results/latest/sensitivity
python3 -m aeb_falsification.final_results   # final runs + all Task 2 tables and plots (after the settings freeze)
```

The current scope uses a reproducible one-dimensional simulator; CARLA is not required. See `aeb_falsification/README.md` for model assumptions, safety definitions, and validation.

The latest corrected results are in `experiment_results/final/`.
`experiment_results/archive_guided/` contains historical preliminary results. Runs go to
`experiment_results/latest/` (git-ignored) unless `--output-dir` is given. Saved failures can be
checked with `python3 -m aeb_falsification.replay <folder>/failures.json`.

## Statistics and confidence intervals

`aeb_falsification.analysis` turns one or more result folders (for example one per
budget) into report-ready statistics and plots:

```bash
python3 -m aeb_falsification.analysis experiment_results/archive_guided \
    --output-dir experiment_results/latest/analysis
```

It writes `summary_stats.csv` (mean, SD, median, 95% percentile-bootstrap CI per
budget/method/metric), `paired_tests.csv` (diversity-aware minus each other method,
paired by seed: mean difference with bootstrap CI, two-sided Wilcoxon signed-rank,
Holm-adjusted p-values over all tests, rank-biserial effect size), `results_table.md`,
`metrics_ci.png`, `coverage_curve_ci.png` and `analysis_settings.json`. Runs with no
failure count as budget + 1 simulations to first failure. Use `--reference` to change
the comparison method. Existing non-empty output folders are not overwritten unless
`--overwrite` is given.

## Failure causes

`aeb_falsification.failure_causes` re-simulates each saved failure with one condition
removed at a time (delay, noise, low friction) and labels the cause: the single
condition whose removal makes the run safe, "friction + delay" when removing either
works, "other combination", or "controller" when it fails even with ideal conditions.
It writes `failure_causes.csv`, `cause_summary.csv`, `cause_breakdown.png` and
`unsafe_region.png`. Same overwrite rule as the analysis script.

## Sensitivity

`aeb_falsification.sensitivity` changes the TTC limit, brake resume distance or time
step one at a time, reruns random, CMA-ES, diversity-aware and archive-guided CMA-ES on
seeds 7000–7029 (budget 100), and reports whether the archive methods' gain over their
non-archive counterparts holds at each setting. It writes `sensitivity.md`,
`sensitivity.png` and CSV tables. Same overwrite rule as the analysis script.

## Regenerate the corrected results

`aeb_falsification.final_results` runs random, CMA-ES, diversity-aware and
archive-guided CMA-ES on seeds 2000–2029 at 100, 300 and 1000 simulations, then
regenerates every Task 2 table and plot into `experiment_results/final/`: run data,
statistics (one folder per archive method as reference), failure causes per budget,
the sensitivity sweep, and `manifest.json` with the git commit used. Run it only
after the settings freeze. Use `--seed-start`, `--seeds` and `--budgets` for a trial
run on other seeds. Same overwrite rule as the analysis script.

To overwrite the committed experiment outputs with a fresh rerun, use:

```bash
MPLBACKEND=Agg python -m aeb_falsification.final_results --workers 2 --overwrite
MPLBACKEND=Agg python -m aeb_falsification.ablation --budget 100 --seeds 6000 30 --noise per_evaluation fixed --output-dir experiment_results/ablation
MPLBACKEND=Agg python -m aeb_falsification.ablation --budget 300 --seeds 6000 30 --noise per_evaluation --output-dir experiment_results/ablation_300
python scripts/render_overview.py
python -m aeb_falsification.visual_replay --failures experiment_results/final/runs/budget_100/failures.json --output experiment_results/final/replay.gif
```

The final pipeline regenerates its CSV tables, statistical plots, failure-condition
analysis and sensitivity outputs. The narrative report must be checked against any
new run rather than assuming the same conclusions.

The older top-level experiment results were rerun after the environment corrections with 100 simulations per method and seeds 0–9. Previous results are preserved in `experiment_results/before_environment_fixes/`.


## CMA-ES baseline

`robustness_guided_search` now uses pycma 4.6.0 with normalized [0, 1]
coordinates, built-in bounded sampling, and initial step size 0.2. It evaluates
exactly the requested simulation budget, including a final partial population.
Complete populations update the mean, covariance, and step size; if the optimizer
stops early, it restarts within the remaining budget. Seeds use a local NumPy
generator, including seed 0, without changing global random state.

It also restarts when stuck: when the rolling median of recent generation-median fitness values has not improved
(relative tolerance 1e-3) for 4 complete generations, or when all step sizes are
below 1e-3. `search/cma_es.py` holds this optimizer; `robustness_guided_search` is
its no-archive configuration.

The objective is unchanged: minimize aggregate safety robustness for non-collisions
and `-10 - impact_speed` for collisions. This is a severity-aware objective, not
formal robustness alone. All existing methods use that score. The diversity
method (`diversity_aware_search`) mutates archived failures; it is not CMA-ES, so the
three-way comparison alone does not isolate archive effects. The archive ablation does.

The saved top-level experiment results use the previous local-search baseline;
they do not measure this CMA-ES implementation. Write new runs to a separate
folder, for example:

```bash
MPLBACKEND=Agg python -m aeb_falsification.experiment_runner --budget 100 --seeds 10 --output-dir experiment_results/my_run
```

Implementation follows the [pycma ask/tell interface](https://cma-es.github.io/apidocs-pycma/cma.evolution_strategy.CMAEvolutionStrategy.html).


The 100-budget, 10-seed comparison from before the foundation fixes is in `experiment_results/cma_es/`; it used the old controller, TTC limit, scenario space and archive categories. Coverage excludes safe outcomes, impact speed is in km/h, and plot dots show individual runs. `settings.json` documents settings and metric definitions. Earlier top-level results remain historical.


## Archive-guided CMA-ES and ablation

`archive_guided_cma_search` is the same CMA-ES with two additions that read the
failure archive: a novelty bonus of 30 for reaching a new failure category (so it
outranks every known category), and restarts centred on the worst failure of the
least-visited category (70% of restarts; the rest are uniform). Switching both off
gives exactly `robustness_guided_search`.

```bash
python -m aeb_falsification.ablation                                   # 30 held-out seeds, budget 100
python -m aeb_falsification.ablation --noise per_evaluation fixed     --output-dir experiment_results/ablation                           # also the noise-seed study
```

It runs CMA-ES without stall restarts, the baseline, each archive component alone,
and both together, with random and archive-mutation search as references. It writes
`summary.csv`, `comparison.csv` (paired differences against the baseline, bootstrap
CIs, Holm-corrected permutation p-values), `ablation.png`, `results.md`, and
`settings.json`. Settings were tuned on seeds 5000–5029; the default evaluation
seeds are 6000–6029, and seeds 2000–2029 were reserved for the final evaluation (now completed and rerun after the restart correction). Results are in
`experiment_results/ablation/` (budget 100) and `experiment_results/ablation_300/`.
The method write-up is `report/method.md`.

**Noise seed.** Every simulation now gets its own reproducible noise seed, derived
from the run seed and evaluation index (`noise="per_evaluation"`, the default for all
methods). Previously one seed was reused for a whole run, so every simulation saw the
same noise sequence. Pass `noise="fixed"` for the old behaviour. Saved scenarios carry
their seed, so replay is unaffected. `experiment_results/task1_defaults/` is the
three-method comparison rerun with these defaults.


### Restart correction after the final experiment freeze

The stall check now smooths generation medians over a rolling window of up to
four generations before comparing with its best value. A single lucky generation
could previously interrupt an otherwise converging search. Both plain CMA-ES and
archive-guided CMA-ES use the corrected rule; budget accounting is unchanged.
The plateau and convergence tests exercise both behaviors.

The ablation and final experiment folders and report tables have now been
regenerated with the corrected rule. See `experiment_results/final/manifest.json`
for the algorithm commit and package versions. Earlier preliminary result folders
remain historical. A viewable safe/collision replay is in
`experiment_results/final/replay.gif`; regenerate it with
`python -m aeb_falsification.visual_replay --failures experiment_results/final/runs/budget_100/failures.json --output experiment_results/final/replay.gif`.
