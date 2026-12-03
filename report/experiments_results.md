# Experiments and Results — corrected restart rule

## Experimental setup

Four methods are compared with exactly 100, 300 and 1,000 simulator calls per run, on seeds 2000–2029 (30 runs per method). The final comparison contains 168,000 search simulations. Counterfactual replays and sensitivity runs are additional calls.

These are corrected reruns of the original final evaluation seeds after a bug fix, not a new untouched evaluation set. The restart correction smooths recent population medians before declaring a stall. No archive bonus or search-space tuning was performed in this rerun. The generating commit and numerical library versions are recorded in `experiment_results/final/manifest.json`.

The model remains a one-dimensional longitudinal encounter, with a 10 s horizon, 0.05 s time step, minimum TTC of 1.0 s, minimum separation of 2 m, and brake resume distance of 10 m. Each simulation has its own reproducible noise seed. All methods share the simulator, bounds, score and archive categories. The two CMA-ES arms share the corrected optimizer; archive guidance is their controlled difference. Archive mutation is a separate search strategy.

## Metrics and statistics

Coverage counts distinct failure-only archive cells: outcome, severity bin, friction region and sensor region. These categories are not independently proven causal mechanisms. Worst impact is the maximum ego speed at first contact within a run, in km/h (0 if no collision). The search score is severity-aware: aggregate safety robustness before collision, and -10 minus impact speed in m/s at collision.

Tables report means and 95% percentile-bootstrap confidence intervals over 30 seeds (10,000 resamples). Paired comparisons use Wilcoxon signed-rank tests and Holm correction across each 45-test analysis table. Bootstrap mean-difference intervals and signed-rank tests describe different aspects of the paired differences; a CI excluding zero need not imply a significant Holm-adjusted p-value. See the generated tables for the full analysis.

## Failure coverage

| Method | 100 simulations | 300 simulations | 1,000 simulations |
|---|---:|---:|---:|
| Random | 13.9 [13.0, 14.7] | 21.6 [20.7, 22.5] | 29.1 [28.6, 29.6] |
| CMA-ES | 11.5 [10.7, 12.3] | 14.5 [13.1, 16.0] | 23.3 [22.1, 24.6] |
| Archive mutation | 16.4 [15.6, 17.3] | 25.3 [24.2, 26.3] | 33.2 [32.8, 33.6] |
| Archive-guided CMA-ES | 14.3 [13.1, 15.4] | 20.1 [18.5, 21.8] | 26.4 [25.0, 27.8] |

## Worst impact speed (km/h)

| Method | 100 simulations | 300 simulations | 1,000 simulations |
|---|---:|---:|---:|
| Random | 38.1 [37.1, 39.0] | 40.6 [39.9, 41.3] | 42.6 [42.2, 43.0] |
| CMA-ES | 44.5 [43.9, 45.0] | 46.7 [46.3, 47.0] | 47.6 [47.5, 47.7] |
| Archive mutation | 42.8 [42.0, 43.6] | 45.1 [44.6, 45.6] | 46.4 [46.1, 46.7] |
| Archive-guided CMA-ES | 42.2 [41.0, 43.4] | 45.8 [45.4, 46.3] | 47.4 [47.3, 47.5] |

## Violating simulations per run

| Method | 100 simulations | 300 simulations | 1,000 simulations |
|---|---:|---:|---:|
| Random | 35.0 [33.2, 36.7] | 103.9 [101.3, 106.4] | 349.7 [345.3, 354.2] |
| CMA-ES | 79.1 [72.9, 84.8] | 269.5 [261.2, 277.0] | 918.9 [905.1, 930.5] |
| Archive mutation | 62.0 [60.6, 63.5] | 189.2 [187.1, 191.1] | 618.0 [612.4, 623.6] |
| Archive-guided CMA-ES | 72.6 [66.9, 78.0] | 255.4 [245.0, 265.0] | 919.8 [906.1, 932.9] |

## Collisions per run

| Method | 100 simulations | 300 simulations | 1,000 simulations |
|---|---:|---:|---:|
| Random | 22.7 [21.0, 24.4] | 69.6 [66.9, 72.3] | 230.9 [227.2, 234.3] |
| CMA-ES | 70.7 [63.6, 77.5] | 256.1 [245.6, 265.6] | 880.0 [863.0, 894.7] |
| Archive mutation | 47.0 [45.0, 49.2] | 140.2 [136.7, 143.6] | 447.7 [440.9, 454.6] |
| Archive-guided CMA-ES | 58.2 [52.0, 64.2] | 226.1 [212.5, 238.9] | 863.6 [846.2, 880.6] |

## Controlled archive comparisons

| Comparison | Budget | Coverage difference [95% CI] | Holm-adjusted p |
|---|---:|---:|---:|
| Archive-guided CMA-ES − CMA-ES | 100 | +2.77 [+1.80, +3.77] | 0.001666 |
| Archive-guided CMA-ES − CMA-ES | 300 | +5.63 [+4.00, +7.33] | 0.0002566 |
| Archive-guided CMA-ES − CMA-ES | 1000 | +3.10 [+1.27, +4.93] | 0.04003 |
| Archive mutation − Random | 100 | +2.57 [+1.43, +3.73] | 0.007919 |
| Archive mutation − Random | 300 | +3.73 [+2.33, +5.10] | 0.001802 |
| Archive mutation − Random | 1000 | +4.13 [+3.47, +4.83] | 6.499e-05 |

Archive-guided CMA-ES versus CMA-ES isolates the two archive additions together (novelty fitness and archive-seeded restarts). The component ablations below distinguish them. Archive mutation versus random measures the complete archive-mutation strategy, not novelty fitness alone.

## Failure-condition counterfactuals

Each saved representative is rerun with delay removed, noise removed, friction restored, and all conditions idealized. Labels describe which removals fix the failure under this model; they are not a complete causal attribution. Shares below are over archived representatives, not all failing simulations.

| Counterfactual label | Share at budget 1,000 |
|---|---:|
| low friction | 46.74% (1572/3363) |
| sensor delay | 4.88% (164/3363) |
| sensor noise | 0.03% (1/3363) |
| friction and delay | 43.65% (1468/3363) |
| other combination | 4.70% (158/3363) |
| controller | 0.00% (0/3363) |

## Sensitivity

One setting is varied at a time: TTC limit, resume distance, and time step, using seeds 7000–7029 and budget 100. The paired coverage-gain CI is above zero in 27 of 28 setting/comparison pairs. These intervals are descriptive and are not corrected for multiple comparisons. Changing the time step also changes the sampled noise sequence, so this is not a noise-coupled numerical convergence proof.

Full values: `experiment_results/final/sensitivity/sensitivity.md`. Plot: `experiment_results/final/sensitivity/sensitivity.png`.

## Ablation and noise study

The corrected optimizer is run without stall restarts, with stall restarts only, with novelty only, with archive restarts only, and with both archive features. Random and archive mutation are references. Seeds 6000–6029 are reused for the correction. Budget 100 includes both per-evaluation and fixed noise; budget 300 uses per-evaluation noise. Archived failures are tested with five fresh noise seeds each.

Budget 100 tables: `experiment_results/ablation/results.md`. Budget 300 tables: `experiment_results/ablation_300/results.md`. Both include paired differences, bootstrap intervals and Holm-adjusted permutation p-values.

## Interpretation

- Budget 100: Archive mutation has the highest mean coverage (16.43); CMA-ES has the highest mean worst impact speed (44.50 km/h). Archive-guided CMA-ES minus CMA-ES coverage is +2.77 categories.
- Budget 300: Archive mutation has the highest mean coverage (25.33); CMA-ES has the highest mean worst impact speed (46.66 km/h). Archive-guided CMA-ES minus CMA-ES coverage is +5.63 categories.
- Budget 1000: Archive mutation has the highest mean coverage (33.23); CMA-ES has the highest mean worst impact speed (47.56 km/h). Archive-guided CMA-ES minus CMA-ES coverage is +3.10 categories.

Ranking the means is descriptive; use the paired-test tables to assess uncertainty. Broad discovery and worst-case severity are separate objectives.

## Reproduction and visual replay

Run `python -m aeb_falsification.final_results --workers 2 --overwrite` to regenerate the final experiment suite and analyses. Run the ablation command with budgets 100 and 300, as documented in the root README. These commands overwrite their selected output folders.

View `experiment_results/final/replay.gif` for actual simulator trajectories of a safe encounter and a saved collision. Recreate it with `python -m aeb_falsification.visual_replay --failures experiment_results/final/runs/budget_100/failures.json --output experiment_results/final/replay.gif`.

## Limitations

- The conclusions apply to this simplified longitudinal point-object model, not real-world AEB certification or CARLA.
- Category coverage depends on a fixed discretization and records operating conditions as well as outcomes.
- Noise, friction and delay counterfactuals are model-dependent and one-at-a-time.
- Exact CMA-ES search paths may differ across platforms or numerical backends even with identical top-level package versions. Saved scenario replay checks the physical outcomes separately.
- Final seeds were reused to correct a documented bug; they should not be described as untouched after this correction.
