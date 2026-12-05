# Results

Mean [95% bootstrap CI] over seeds. Runs with no failure count
as budget + 1 simulations to first failure (shown as censored).

## 100 simulations per run (n = 30 seeds)

| Method | Distinct failure categories | Worst impact speed (km/h) | Violating simulations | Collisions | Simulations to first failure |
|---|---:|---:|---:|---:|---:|
| Random | 13.9 [13.0, 14.7] | 38.1 [37.1, 39.0] | 35.0 [33.2, 36.7] | 22.7 [21.0, 24.4] | 3.2 [2.2, 4.4] |
| CMA-ES | 11.5 [10.7, 12.3] | 44.5 [43.9, 45.0] | 79.1 [72.9, 84.8] | 70.7 [63.6, 77.5] | 7.5 [4.4, 11.1] |
| Diversity-aware | 16.4 [15.6, 17.3] | 42.8 [42.0, 43.6] | 62.0 [60.6, 63.5] | 47.0 [45.0, 49.2] | 3.2 [2.2, 4.5] |
| Archive-guided CMA-ES | 14.3 [13.1, 15.4] | 42.2 [41.0, 43.4] | 72.6 [66.9, 78.0] | 58.2 [52.0, 64.2] | 7.5 [4.4, 11.2] |

## 300 simulations per run (n = 30 seeds)

| Method | Distinct failure categories | Worst impact speed (km/h) | Violating simulations | Collisions | Simulations to first failure |
|---|---:|---:|---:|---:|---:|
| Random | 21.6 [20.7, 22.5] | 40.6 [39.9, 41.3] | 103.9 [101.3, 106.4] | 69.6 [66.9, 72.3] | 3.2 [2.2, 4.5] |
| CMA-ES | 14.5 [13.1, 16.0] | 46.7 [46.3, 47.0] | 269.5 [261.2, 277.0] | 256.1 [245.6, 265.6] | 7.5 [4.5, 11.1] |
| Diversity-aware | 25.3 [24.2, 26.3] | 45.1 [44.6, 45.6] | 189.2 [187.1, 191.1] | 140.2 [136.7, 143.6] | 3.2 [2.1, 4.4] |
| Archive-guided CMA-ES | 20.1 [18.5, 21.8] | 45.8 [45.4, 46.3] | 255.4 [245.0, 265.0] | 226.1 [212.5, 238.9] | 7.5 [4.4, 11.1] |

## 1000 simulations per run (n = 30 seeds)

| Method | Distinct failure categories | Worst impact speed (km/h) | Violating simulations | Collisions | Simulations to first failure |
|---|---:|---:|---:|---:|---:|
| Random | 29.1 [28.6, 29.6] | 42.6 [42.2, 43.0] | 349.7 [345.3, 354.2] | 230.9 [227.2, 234.3] | 3.2 [2.2, 4.5] |
| CMA-ES | 23.3 [22.1, 24.6] | 47.6 [47.5, 47.7] | 918.9 [905.1, 930.5] | 880.0 [863.0, 894.7] | 7.5 [4.5, 11.1] |
| Diversity-aware | 33.2 [32.8, 33.6] | 46.4 [46.1, 46.7] | 618.0 [612.4, 623.6] | 447.7 [440.9, 454.6] | 3.2 [2.2, 4.5] |
| Archive-guided CMA-ES | 26.4 [25.0, 27.8] | 47.4 [47.3, 47.5] | 919.8 [906.1, 932.9] | 863.6 [846.2, 880.6] | 7.5 [4.4, 11.1] |

## Paired comparisons: Archive-guided CMA-ES minus each other method

Wilcoxon signed-rank, two-sided, paired by seed. Holm correction across
all 45 tests. Effect size = matched-pairs rank-biserial r.

| Budget | Metric | vs | Mean difference [95% CI] | p | p (Holm) | r |
|---:|---|---|---:|---:|---:|---:|
| 100 | Distinct failure categories | Random | +0.43 [-1.20, +1.97] | 0.42 | 1 | +0.17 |
| 100 | Worst impact speed (km/h) | Random | +4.15 [+2.49, +5.65] | 6.3e-05 | 0.0017 | +0.78 |
| 100 | Violating simulations | Random | +37.57 [+31.47, +43.70] | 1.7e-06 | 7.1e-05 | +1.00 |
| 100 | Collisions | Random | +35.53 [+28.67, +42.13] | 1.9e-06 | 7.1e-05 | +1.00 |
| 100 | Simulations to first failure | Random | +4.30 [+1.07, +7.87] | 0.022 | 0.32 | +0.57 |
| 100 | Distinct failure categories | CMA-ES | +2.77 [+1.80, +3.77] | 6e-05 | 0.0017 | +0.90 |
| 100 | Worst impact speed (km/h) | CMA-ES | -2.26 [-3.53, -1.16] | 0.00028 | 0.0068 | -0.72 |
| 100 | Violating simulations | CMA-ES | -6.50 [-10.20, -3.20] | 0.00094 | 0.021 | -0.70 |
| 100 | Collisions | CMA-ES | -12.43 [-16.67, -8.23] | 2.8e-05 | 0.00082 | -0.88 |
| 100 | Simulations to first failure | CMA-ES | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 100 | Distinct failure categories | Diversity-aware | -2.13 [-3.57, -0.73] | 0.013 | 0.23 | -0.52 |
| 100 | Worst impact speed (km/h) | Diversity-aware | -0.59 [-1.89, +0.62] | 0.7 | 1 | -0.08 |
| 100 | Violating simulations | Diversity-aware | +10.57 [+5.07, +15.80] | 0.0012 | 0.025 | +0.68 |
| 100 | Collisions | Diversity-aware | +11.20 [+5.57, +16.63] | 0.0016 | 0.033 | +0.66 |
| 100 | Simulations to first failure | Diversity-aware | +4.30 [+1.13, +7.83] | 0.022 | 0.32 | +0.57 |
| 300 | Distinct failure categories | Random | -1.50 [-3.27, +0.33] | 0.13 | 1 | -0.33 |
| 300 | Worst impact speed (km/h) | Random | +5.21 [+4.31, +6.11] | 1.9e-09 | 8.4e-08 | +1.00 |
| 300 | Violating simulations | Random | +151.50 [+140.60, +162.03] | 1.7e-06 | 7.1e-05 | +1.00 |
| 300 | Collisions | Random | +156.50 [+142.23, +170.53] | 1.7e-06 | 7.1e-05 | +1.00 |
| 300 | Simulations to first failure | Random | +4.30 [+1.23, +8.00] | 0.022 | 0.32 | +0.57 |
| 300 | Distinct failure categories | CMA-ES | +5.63 [+4.00, +7.33] | 8.3e-06 | 0.00026 | +0.96 |
| 300 | Worst impact speed (km/h) | CMA-ES | -0.81 [-1.23, -0.39] | 0.00021 | 0.0052 | -0.73 |
| 300 | Violating simulations | CMA-ES | -14.10 [-23.40, -5.77] | 0.0033 | 0.059 | -0.62 |
| 300 | Collisions | CMA-ES | -29.97 [-41.97, -19.13] | 2.5e-05 | 0.00074 | -0.88 |
| 300 | Simulations to first failure | CMA-ES | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 300 | Distinct failure categories | Diversity-aware | -5.23 [-7.17, -3.13] | 0.00015 | 0.004 | -0.82 |
| 300 | Worst impact speed (km/h) | Diversity-aware | +0.74 [+0.17, +1.27] | 0.014 | 0.23 | +0.51 |
| 300 | Violating simulations | Diversity-aware | +66.20 [+56.87, +75.23] | 1.7e-06 | 7.1e-05 | +1.00 |
| 300 | Collisions | Diversity-aware | +85.93 [+73.30, +98.27] | 1.9e-06 | 7.1e-05 | +1.00 |
| 300 | Simulations to first failure | Diversity-aware | +4.30 [+1.13, +8.00] | 0.022 | 0.32 | +0.57 |
| 1000 | Distinct failure categories | Random | -2.67 [-4.17, -1.30] | 0.00079 | 0.018 | -0.71 |
| 1000 | Worst impact speed (km/h) | Random | +4.84 [+4.41, +5.29] | 1.9e-09 | 8.4e-08 | +1.00 |
| 1000 | Violating simulations | Random | +570.10 [+553.90, +585.77] | 1.7e-06 | 7.1e-05 | +1.00 |
| 1000 | Collisions | Random | +632.73 [+613.50, +651.07] | 1.7e-06 | 7.1e-05 | +1.00 |
| 1000 | Simulations to first failure | Random | +4.30 [+1.20, +7.93] | 0.022 | 0.32 | +0.57 |
| 1000 | Distinct failure categories | CMA-ES | +3.10 [+1.27, +4.93] | 0.0021 | 0.04 | +0.65 |
| 1000 | Worst impact speed (km/h) | CMA-ES | -0.14 [-0.29, +0.01] | 0.13 | 1 | -0.32 |
| 1000 | Violating simulations | CMA-ES | +0.90 [-12.77, +14.23] | 0.89 | 1 | +0.03 |
| 1000 | Collisions | CMA-ES | -16.40 [-32.37, -0.33] | 0.064 | 0.58 | -0.39 |
| 1000 | Simulations to first failure | CMA-ES | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 1000 | Distinct failure categories | Diversity-aware | -6.80 [-8.23, -5.43] | 1.7e-06 | 7.1e-05 | -1.00 |
| 1000 | Worst impact speed (km/h) | Diversity-aware | +1.04 [+0.72, +1.37] | 3.2e-06 | 0.0001 | +0.88 |
| 1000 | Violating simulations | Diversity-aware | +301.73 [+286.63, +315.87] | 1.7e-06 | 7.1e-05 | +1.00 |
| 1000 | Collisions | Diversity-aware | +415.90 [+396.03, +434.90] | 1.9e-09 | 8.4e-08 | +1.00 |
| 1000 | Simulations to first failure | Diversity-aware | +4.30 [+1.10, +7.97] | 0.022 | 0.32 | +0.57 |
