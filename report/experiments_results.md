# Experiments and Results

> **Draft.** Sections marked **TODO (final run)** are filled in from
> `experiment_results/final/` after the settings freeze. Everything else is final
> unless the frozen settings differ from the current defaults.

## Research question

Can diversity-aware falsification discover more distinct and more severe AEB failure
modes than random testing and robustness-only search, under the same simulation
budget?

## Experimental setup

**Methods.** We compare four methods, described in the Method section:

| Method | Search | Uses the failure archive |
|---|---|:-:|
| Random | uniform sampling of $X$ | – |
| CMA-ES | robustness-guided CMA-ES with stall restarts | – |
| Diversity-aware | archive mutation search | ✓ |
| Archive-guided CMA-ES | CMA-ES + novelty fitness + archive-seeded restarts | ✓ |

Each archive method has a natural baseline without the archive: diversity-aware
against random, archive-guided CMA-ES against CMA-ES. Comparing each pair isolates
the archive's contribution from the choice of optimizer.

**Budgets and seeds.** Every method gets exactly the same number of simulator calls
per run: 100, 300 or 1000. Each method runs once per seed on 30 seeds, 2000–2029.
Seeds were kept apart by purpose so that no result is evaluated on the seeds used to
build or tune it:

| Seeds | Used for |
|---|---|
| 0–9, 1000–1029, 3000–3029, 4000–4029 | development of the simulator and searches |
| 5000–5029 | tuning the archive-guided CMA-ES settings |
| 6000–6029 | archive ablation |
| 7000–7029 | sensitivity analysis (this section) |
| **2000–2029** | **final comparison (this section); unused until the settings freeze** |

**Frozen settings.** All simulator, controller and search parameters were frozen
before the final runs. The simulation uses $\Delta t = 0.05$ s, a 10 s horizon, a TTC
limit of 1.0 s, a 2 m minimum separation and a 10 m brake resume distance. Sensor
noise uses one seed per simulation.
**TODO (final run):** add the git commit from `experiment_results/final/manifest.json`.

**Reproducing.** One command reruns every experiment in this section and regenerates
all tables and figures:

```bash
python -m aeb_falsification.final_results
```

## Metrics

Per run we record:

- **Failure coverage:** the number of distinct archive cells reached (Method,
  "Failure archive"). This is our measure of failure diversity.
- **Worst impact speed:** the highest ego speed at first contact over the run, in
  km/h; 0 if the run has no collision.
- **Violations and collisions:** how many of the run's simulations violate any
  requirement, and how many collide.
- **Simulations to first failure:** the index of the first violating simulation. A
  run that never fails is recorded as budget + 1 (censored), which is conservative.

## Statistical analysis

For each method and budget we report the mean over the 30 seeds with a 95%
percentile-bootstrap confidence interval (10,000 resamples).

Methods are compared in pairs on the same seeds. For each pair we report the mean
paired difference with its bootstrap CI and a two-sided Wilcoxon signed-rank test.
Zero differences are dropped. The p-value is exact when there are no ties (up to 50
pairs) or by enumeration of sign flips (up to 13 pairs with ties); otherwise it uses
the normal approximation with tie correction. Effect size is the matched-pairs
rank-biserial correlation $r \in [-1, 1]$. Holm's correction controls the
family-wise error across all tests in one comparison table (every metric, budget and
opponent). The implementation matches SciPy's `wilcoxon` and `bootstrap`.

The ablation in the Method section uses a sign-flip permutation test instead. Both
are paired, distribution-free tests of the same hypothesis, so the conclusions are
comparable.

## Results

### Failure diversity

**TODO (final run):** table of mean failure coverage [95% CI] per method and budget,
from `analysis_diversity_aware/results_table.md`.

**TODO (final run):** Figure: coverage against simulations used, 95% CI band
(`analysis_diversity_aware/coverage_curve_ci.png`).

**TODO (final run):** two to three sentences. Which method reaches the most cells at
each budget? Does the gap grow with budget?

### Severity

**TODO (final run):** worst impact speed per method and budget, and whether the
archive methods give up severity for diversity. The ablation found a cost of 1–2 km/h
at budgets 100 and 300.

### Efficiency

**TODO (final run):** simulations to first failure, violations and collisions per
method. CMA-ES is expected to produce the most collisions, because it concentrates
on the most severe region.

### Paired comparisons

**TODO (final run):** the archive-method rows from
`analysis_diversity_aware/paired_tests.csv` and `analysis_archive_cma/paired_tests.csv`:
mean difference [95% CI], Holm-adjusted p and $r$.

### Failure causes

The archive's friction and sensor regions record the *conditions* under which a
failure occurred, not what *caused* it. To identify causes we re-simulate every
archived failure with one condition removed at a time: sensor delay set to 0 s,
noise to 0 m, and friction to 1.0. We then re-simulate it with all three removed.
Each failure is labelled by which removals make it safe:

| Label | Rule | Pitch taxonomy |
|---|---|---|
| Low friction | only restoring friction makes it safe | under-braking on low friction |
| Sensor delay | only removing delay makes it safe | late braking |
| Sensor noise | only removing noise makes it safe | missed detection |
| Friction + delay | removing either one alone makes it safe | – |
| Other combination | another set of removals, or only all three together | – |
| Controller | still fails with ideal conditions | – |

Because every searched scenario is avoidable by ideal braking (Method), a
"controller" label would mean the controller itself fails with perfect inputs.

This is a one-at-a-time counterfactual: it shows which conditions are each
*sufficient to fix* a failure, not how much each contributes. The analysis runs on
the archived representatives, one per cell per run, so shares are over distinct
failure categories, not over all failing simulations.

**TODO (final run):** cause shares per method and per failure type
(`failure_causes/budget_*/cause_summary.csv`), the cause breakdown figure
(`cause_breakdown.png`) and the unsafe-region figure (`unsafe_region.png`). On
development data, low friction alone explained about half of the failure categories
and most collisions, friction or delay explained most of the rest, and noise alone
explained none. Check whether this holds on the final seeds.

### Sensitivity to modelling choices

Three settings are modelling choices rather than properties of the system under
test: the TTC safety limit, the brake resume distance and the simulation time step.
We varied each in turn, holding the others at their defaults, and reran all four
methods on seeds 7000–7029 at budget 100.

Mean failure coverage (defaults marked *):

| Setting | Value | Random | CMA-ES | Diversity-aware | Archive-guided CMA-ES |
|---|---:|---:|---:|---:|---:|
| TTC limit (s) | 0.5 | 12.4 | 10.1 | **13.9** | 10.9 |
| | 0.75 | 12.4 | 10.2 | **13.9** | 11.2 |
| | 1.0* | 14.0 | 11.5 | **16.7** | 14.6 |
| | 1.25 | 18.4 | 13.4 | **21.4** | 16.7 |
| | 1.5 | 20.5 | 14.5 | **22.7** | 18.1 |
| Resume distance (m) | 5 | 14.0 | 11.4 | **16.7** | 14.4 |
| | 7.5 | 14.0 | 11.3 | **16.7** | 14.6 |
| | 10* | 14.0 | 11.5 | **16.7** | 14.6 |
| | 15 | 14.0 | 11.5 | **16.7** | 14.9 |
| | 20 | 14.0 | 11.1 | **16.7** | 14.7 |
| Time step (s) | 0.01 | 13.4 | 10.7 | **16.4** | 12.9 |
| | 0.025 | 13.6 | 10.9 | **16.3** | 13.1 |
| | 0.05* | 14.0 | 11.5 | **16.7** | 14.6 |
| | 0.1 | 15.0 | 10.6 | **16.3** | 13.5 |

Archive gain: paired difference in failure coverage against each archive method's
no-archive baseline [95% bootstrap CI]:

| Setting | Value | Diversity-aware − random | Archive-guided CMA-ES − CMA-ES |
|---|---:|---|---|
| TTC limit (s) | 0.5 | +1.5 [+0.5, +2.4] | +0.8 [−0.1, +1.8] |
| | 0.75 | +1.5 [+0.5, +2.4] | +1.0 [−0.0, +2.0] |
| | 1.0* | +2.7 [+1.4, +4.0] | +3.1 [+1.8, +4.5] |
| | 1.25 | +3.1 [+1.9, +4.3] | +3.3 [+1.7, +5.0] |
| | 1.5 | +2.1 [+0.7, +3.4] | +3.6 [+1.9, +5.4] |
| Resume distance (m) | 5 | +2.7 [+1.4, +4.0] | +3.0 [+1.6, +4.4] |
| | 7.5 | +2.7 [+1.3, +4.0] | +3.3 [+1.9, +4.6] |
| | 10* | +2.7 [+1.4, +4.0] | +3.1 [+1.8, +4.5] |
| | 15 | +2.7 [+1.4, +4.0] | +3.4 [+2.0, +4.6] |
| | 20 | +2.7 [+1.3, +4.0] | +3.5 [+2.2, +4.8] |
| Time step (s) | 0.01 | +3.0 [+1.8, +4.0] | +2.2 [+0.9, +3.5] |
| | 0.025 | +2.7 [+1.5, +3.9] | +2.2 [+1.0, +3.3] |
| | 0.05* | +2.7 [+1.4, +4.0] | +3.1 [+1.8, +4.5] |
| | 0.1 | +1.3 [+0.1, +2.5] | +2.9 [+1.6, +4.3] |

Figure: `sensitivity/sensitivity.png`.

The main findings:

1. **The archive gain is robust.** The CI excludes zero in 26 of 28 cases. The two
   exceptions are archive-guided CMA-ES at strict TTC limits of 0.5 and 0.75 s. There
   the gain shrinks to about one category and the CI just reaches zero. A stricter
   limit produces fewer TTC violations, so there are fewer distinct cells to spread
   over.
2. **Diversity-aware search reaches the most cells at every setting.** The ranking
   diversity-aware > random > CMA-ES holds in all 14 configurations.
3. **The TTC limit changes coverage the most.** Looser limits make more scenarios
   count as violations, so every method reaches more cells, by up to 9 categories for
   diversity-aware search.
4. **The resume distance does not change which scenarios fail.** Varying it from 5
   to 20 m changes the trajectory in most simulations but never the outcome: failures
   happen on the first approach, before braking would release. Random and
   diversity-aware results are identical across these settings. The two CMA-ES
   methods move by at most 0.4 categories from their defaults, because the small
   trajectory changes alter their search path.
5. **The default time step is adequate.** Refining $\Delta t$ from 0.05 to 0.01 s
   changes mean coverage by at most 1.7 categories. Every method's mean stays within
   about 2 categories of its default value, and the archive gain stays positive.
   Changing $\Delta t$ also changes the noise realization, so part of this variation
   is noise, not discretization.

At budget 100, archive-guided CMA-ES always beats CMA-ES but usually not random
search. It is ahead of random only when the TTC limit and time step are at their
defaults (14.6 vs. 14.0), and behind it in the other 7 settings. Its benefit is
relative to its own optimizer; the archive mutation search is the stronger
diversity method at this budget. The ablation found the same at budget 100.

## Threats to validity

- **Coverage depends on the archive grid.** A different discretization of severity,
  friction or sensor quality would change the counts. The grid was fixed before any
  final run and is the same for every method.
- **Failure-cause labels are counterfactual and one-at-a-time.** They show which
  single changes fix a failure, not a full attribution. They are computed on one
  representative per archive cell.
- **Multiple comparisons.** Holm's correction is conservative, so a few real but
  small effects may not reach significance. The sensitivity CIs are not corrected
  and are used descriptively.
- **Simulator fidelity.** The results hold for the one-dimensional model described in
  the Method section. They are not validated on a high-fidelity simulator.

## Summary

**TODO (final run):** answer the research question in three or four sentences, using
the final paired comparisons.
