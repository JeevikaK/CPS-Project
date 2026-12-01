# Experiments and Results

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
noise uses one seed per simulation. The search and simulator code is the Task 1 code
as merged (commit `31b45f7`), unchanged. The final results were produced at commit
`467a397` with no uncommitted changes, as recorded in
`experiment_results/final/manifest.json`.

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

All numbers are means over the 30 final seeds with 95% bootstrap CIs. Full tables are
in `experiment_results/final/analysis_diversity_aware/results_table.md` and
`analysis_archive_cma/results_table.md`.

### Failure diversity

Mean failure coverage (distinct archive cells) [95% CI]:

| Method | 100 simulations | 300 simulations | 1000 simulations |
|---|---:|---:|---:|
| Random | 13.9 [13.0, 14.7] | 21.6 [20.7, 22.5] | 29.1 [28.6, 29.6] |
| CMA-ES | 11.4 [10.3, 12.5] | 16.6 [15.1, 18.0] | 22.8 [21.8, 24.0] |
| Diversity-aware | **16.4** [15.6, 17.3] | **25.3** [24.2, 26.3] | **33.2** [32.8, 33.6] |
| Archive-guided CMA-ES | 13.3 [11.7, 14.8] | 20.6 [18.9, 22.2] | 27.6 [26.3, 28.8] |

Figure: coverage against simulations used
(`analysis_diversity_aware/coverage_curve_ci.png`).

Diversity-aware search reaches the most failure cells at every budget, and its lead
grows with the budget: 2.6 cells more than random at 100 simulations and 4.1 at 1000,
and 5.0 to 10.4 more than CMA-ES. Its curve separates from the others after about
20 simulations and stays above them. CMA-ES reaches the fewest cells at every budget,
because it converges on one severe region. Archive-guided CMA-ES recovers part of
that gap, reaching 1.9 to 4.8 more cells than CMA-ES, but stays at or slightly below
random search.

### Severity

Mean worst impact speed per run (km/h):

| Method | 100 | 300 | 1000 |
|---|---:|---:|---:|
| Random | 38.1 | 40.6 | 42.6 |
| CMA-ES | **43.3** | **46.2** | **47.3** |
| Diversity-aware | 42.8 | 45.1 | 46.4 |
| Archive-guided CMA-ES | 41.9 | 45.7 | **47.3** |

The archive methods find collisions nearly as severe as the robustness-only search.
Diversity-aware search is 0.5 to 1.1 km/h below CMA-ES, and archive-guided CMA-ES
matches CMA-ES at 1000 simulations. Both are 3.8 to 5.0 km/h above random search at
every budget. Diversity therefore costs about 1 km/h of worst-case severity, while
random search gives up about 5 km/h.

### Efficiency

| Method | Violating sims (100 / 300 / 1000) | Collisions (100 / 300 / 1000) | Sims to first failure |
|---|---:|---:|---:|
| Random | 35 / 104 / 350 | 23 / 70 / 231 | 3.2 |
| CMA-ES | 75 / 257 / 893 | 67 / 240 / 847 | 11.1 |
| Diversity-aware | 62 / 189 / 618 | 47 / 140 / 448 | 3.2 |
| Archive-guided CMA-ES | 69 / 247 / 904 | 56 / 219 / 839 | 11.1 |

The CMA-ES methods spend most of their budget on violating scenarios: about 90% at
1000 simulations, almost all of them collisions. They are counting the same few
failure cells many times. Diversity-aware search produces fewer violations (62%) but
spreads them over more cells.

All methods find their first failure quickly. Random and diversity-aware search take
3.2 simulations on average and the CMA-ES methods 11.1. The pairs are identical by
construction: diversity-aware search starts with uniform samples drawn like random
search, and archive-guided CMA-ES behaves exactly like CMA-ES until its archive holds
a failure. Failures are common in the scenario space, so finding *a* failure is
easy; finding *different* failures is what separates the methods.

### Paired comparisons

Diversity-aware minus each other method, on the same seeds. Holm correction over the
45 tests in this table; $r$ is the rank-biserial effect size.

| Budget | Metric | vs | Difference [95% CI] | p (Holm) | $r$ |
|---:|---|---|---:|---:|---:|
| 100 | Failure coverage | Random | +2.6 [+1.4, +3.7] | 0.0095 | +0.77 |
| 300 | Failure coverage | Random | +3.7 [+2.3, +5.1] | 0.0021 | +0.84 |
| 1000 | Failure coverage | Random | +4.1 [+3.5, +4.8] | < 0.001 | +1.00 |
| 100 | Failure coverage | CMA-ES | +5.0 [+3.5, +6.6] | < 0.001 | +0.91 |
| 300 | Failure coverage | CMA-ES | +8.8 [+6.7, +10.7] | < 0.001 | +0.94 |
| 1000 | Failure coverage | CMA-ES | +10.4 [+9.2, +11.5] | < 0.001 | +1.00 |
| 100 | Failure coverage | Archive-guided CMA-ES | +3.1 [+1.4, +4.9] | 0.052 | +0.63 |
| 300 | Failure coverage | Archive-guided CMA-ES | +4.8 [+2.8, +6.5] | 0.0042 | +0.77 |
| 1000 | Failure coverage | Archive-guided CMA-ES | +5.6 [+4.4, +7.0] | < 0.001 | +0.99 |
| 100 | Worst impact (km/h) | Random | +4.7 [+3.6, +5.9] | < 0.001 | +0.99 |
| 1000 | Worst impact (km/h) | Random | +3.8 [+3.3, +4.3] | < 0.001 | +1.00 |
| 100 | Worst impact (km/h) | CMA-ES | −0.5 [−2.2, +1.6] | 0.48 | −0.37 |
| 300 | Worst impact (km/h) | CMA-ES | −1.1 [−1.7, −0.5] | 0.015 | −0.67 |
| 1000 | Worst impact (km/h) | CMA-ES | −0.9 [−1.2, −0.6] | < 0.001 | −0.85 |

Archive-guided CMA-ES minus CMA-ES (same optimizer, with and without the archive;
Holm over the 45 tests in `analysis_archive_cma/paired_tests.csv`):

| Budget | Failure coverage [95% CI] | p (Holm) | $r$ | Worst impact (km/h) [95% CI] |
|---:|---:|---:|---:|---:|
| 100 | +1.9 [+0.6, +3.1] | 0.25 | +0.55 | −1.5 [−2.6, −0.4] |
| 300 | +4.0 [+1.7, +6.3] | 0.11 | +0.60 | −0.6 [−1.1, −0.0] |
| 1000 | +4.8 [+3.0, +6.5] | 0.0043 | +0.80 | −0.0 [−0.2, +0.2] |

Every coverage gain of diversity-aware search is significant after correction except
against archive-guided CMA-ES at budget 100 (p = 0.052), where the CI still excludes
zero. For the same-optimizer comparison, the archive's coverage gain has a CI above
zero at every budget, but Holm's correction across 45 tests leaves it significant
only at 1000 simulations. This agrees with the ablation on seeds 6000–6029, which
used fewer tests per family and found the gain significant at 100 and 300. The gain
grows with the budget, while its severity cost shrinks to zero.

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

Cause shares over all archived failures at 1000 simulations (n = 3,383 failure
categories, all methods):

| Cause | All failures | Collisions | Unsafe separation | Unsafe TTC |
|---|---:|---:|---:|---:|
| Low friction | **47%** | **82%** | 34% | 12% |
| Sensor delay | 5% | 1% | 4% | 14% |
| Sensor noise | < 0.1% | 0% | < 0.1% | 0% |
| Friction + delay | 44% | 7% | **61%** | **71%** |
| Other combination | 5% | 11% | 1% | 3% |
| Controller | 0% | 0% | 0% | 0% |

Figures: `failure_causes/budget_1000/cause_breakdown.png` (shares per method and
failure type) and `unsafe_region.png` (failures in the scenario space, coloured by
cause). The shares at 100 and 300 simulations differ by at most 2 percentage points.

1. **Low friction is the dominant cause, and the only one behind most collisions.**
   Restoring dry-road friction alone prevents 82% of collision categories. On
   low-friction roads the controller's fixed TTC thresholds trigger braking too late
   for the reduced deceleration it can achieve.
2. **Delay matters mostly for the milder violations.** For separation and TTC
   violations, removing *either* friction loss or sensor delay is usually enough
   (61% and 71%). Delay alone causes 14% of TTC violations.
3. **Sensor noise alone almost never causes a failure:** 3 of 3,383 failure
   categories at 1000 simulations, and none at 100 or 300. Noise is independent
   per sample (at most 1 m standard deviation), and braking latches once triggered.
   An occasional low reading therefore starts braking early, and a high reading
   delays it by about one 0.05 s sample. The pitch's "missed detection" mode
   barely arises in this model within the searched noise range.
4. **No failure is the controller's fault alone.** Every failure becomes safe with
   ideal friction and sensing. This is expected, since every searched scenario is
   avoidable by ideal braking.
5. **The methods find the same mix of causes.** Every method's shares are within
   about 6 percentage points of the overall shares. Diversity-aware search finds the
   most delay-only failures (5–7%, against 2–5% for the other methods). The archive changes *how many* distinct failures are
   found, not *which kind*.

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

Figure: `experiment_results/final/sensitivity/sensitivity.png`.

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

Diversity-aware falsification discovers more distinct AEB failure modes than both
random testing and robustness-only search, at every budget tested. Against random
search it finds 2.6–4.1 more failure categories and collisions 3.8–4.7 km/h more
severe. Against CMA-ES it finds 5.0–10.4 more categories at a cost of about 1 km/h in
worst-case severity. Holding the optimizer fixed, adding the archive to CMA-ES raises
coverage by 1.9–4.8 categories, and the gain grows with the budget. The archive
mutation search remains the stronger diversity method, however. These conclusions
hold across the TTC limit, brake resume distance and time step settings we tested.
Most discovered failures come from low road friction, alone or combined with sensor
delay. Sensor noise alone almost never caused one.
