# Results

Mean [95% bootstrap CI] over seeds. Runs with no failure count
as budget + 1 simulations to first failure (shown as censored).

## 100 simulations per run (n = 30 seeds)

| Method | Distinct failure categories | Worst impact speed (km/h) | Violating simulations | Collisions | Simulations to first failure |
|---|---:|---:|---:|---:|---:|
| Random | 13.9 [13.0, 14.7] | 38.1 [37.1, 39.0] | 35.0 [33.2, 36.7] | 22.7 [21.0, 24.4] | 3.2 [2.2, 4.4] |
| CMA-ES | 11.4 [10.3, 12.5] | 43.3 [41.5, 44.7] | 75.3 [66.9, 82.5] | 67.2 [58.8, 74.9] | 11.1 [5.1, 18.9] |
| Diversity-aware | 16.4 [15.6, 17.3] | 42.8 [42.0, 43.6] | 62.0 [60.6, 63.5] | 47.0 [45.0, 49.2] | 3.2 [2.2, 4.5] |
| Archive-guided CMA-ES | 13.3 [11.7, 14.8] | 41.9 [40.0, 43.4] | 68.8 [61.1, 75.7] | 56.3 [48.9, 63.2] | 11.1 [5.1, 19.1] |

## 300 simulations per run (n = 30 seeds)

| Method | Distinct failure categories | Worst impact speed (km/h) | Violating simulations | Collisions | Simulations to first failure |
|---|---:|---:|---:|---:|---:|
| Random | 21.6 [20.7, 22.5] | 40.6 [39.9, 41.3] | 103.9 [101.3, 106.4] | 69.6 [66.9, 72.3] | 3.2 [2.2, 4.5] |
| CMA-ES | 16.6 [15.1, 18.0] | 46.2 [45.9, 46.5] | 257.2 [245.6, 267.4] | 240.1 [227.2, 252.3] | 11.1 [5.1, 19.0] |
| Diversity-aware | 25.3 [24.2, 26.3] | 45.1 [44.6, 45.6] | 189.2 [187.1, 191.1] | 140.2 [136.7, 143.6] | 3.2 [2.1, 4.4] |
| Archive-guided CMA-ES | 20.6 [18.9, 22.2] | 45.7 [45.1, 46.1] | 246.7 [234.1, 257.9] | 218.7 [204.5, 231.9] | 11.1 [5.1, 19.0] |

## 1000 simulations per run (n = 30 seeds)

| Method | Distinct failure categories | Worst impact speed (km/h) | Violating simulations | Collisions | Simulations to first failure |
|---|---:|---:|---:|---:|---:|
| Random | 29.1 [28.6, 29.6] | 42.6 [42.2, 43.0] | 349.7 [345.3, 354.2] | 230.9 [227.2, 234.3] | 3.2 [2.2, 4.5] |
| CMA-ES | 22.8 [21.8, 24.0] | 47.3 [47.2, 47.4] | 893.2 [879.0, 906.6] | 846.9 [829.5, 864.0] | 11.1 [5.1, 19.3] |
| Diversity-aware | 33.2 [32.8, 33.6] | 46.4 [46.1, 46.7] | 618.0 [612.4, 623.6] | 447.7 [440.9, 454.6] | 3.2 [2.2, 4.5] |
| Archive-guided CMA-ES | 27.6 [26.3, 28.8] | 47.3 [47.1, 47.4] | 903.5 [888.8, 917.1] | 839.3 [821.7, 856.0] | 11.1 [5.2, 19.1] |

## Paired comparisons: Diversity-aware minus each other method

Wilcoxon signed-rank, two-sided, paired by seed. Holm correction across
all 45 tests. Effect size = matched-pairs rank-biserial r.

| Budget | Metric | vs | Mean difference [95% CI] | p | p (Holm) | r |
|---:|---|---|---:|---:|---:|---:|
| 100 | Distinct failure categories | Random | +2.57 [+1.43, +3.73] | 0.00053 | 0.0095 | +0.77 |
| 100 | Worst impact speed (km/h) | Random | +4.74 [+3.59, +5.94] | 5.6e-09 | 2.5e-07 | +0.99 |
| 100 | Violating simulations | Random | +27.00 [+24.57, +29.47] | 1.7e-06 | 6.8e-05 | +1.00 |
| 100 | Collisions | Random | +24.33 [+21.47, +27.30] | 1.7e-06 | 6.8e-05 | +1.00 |
| 100 | Simulations to first failure | Random | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 100 | Distinct failure categories | CMA-ES | +5.00 [+3.47, +6.57] | 1.3e-05 | 0.00029 | +0.91 |
| 100 | Worst impact speed (km/h) | CMA-ES | -0.51 [-2.22, +1.61] | 0.08 | 0.48 | -0.37 |
| 100 | Violating simulations | CMA-ES | -13.30 [-20.37, -5.00] | 0.0028 | 0.045 | -0.62 |
| 100 | Collisions | CMA-ES | -20.13 [-27.97, -11.50] | 0.00028 | 0.0053 | -0.76 |
| 100 | Simulations to first failure | CMA-ES | -7.93 [-15.67, -1.93] | 0.021 | 0.27 | -0.58 |
| 100 | Distinct failure categories | Archive-guided CMA-ES | +3.13 [+1.43, +4.93] | 0.0035 | 0.052 | +0.63 |
| 100 | Worst impact speed (km/h) | Archive-guided CMA-ES | +0.96 [-0.92, +3.13] | 1 | 1 | -0.00 |
| 100 | Violating simulations | Archive-guided CMA-ES | -6.83 [-13.77, +0.97] | 0.03 | 0.27 | -0.45 |
| 100 | Collisions | Archive-guided CMA-ES | -9.23 [-16.37, -1.80] | 0.016 | 0.23 | -0.50 |
| 100 | Simulations to first failure | Archive-guided CMA-ES | -7.93 [-15.80, -1.90] | 0.021 | 0.27 | -0.58 |
| 300 | Distinct failure categories | Random | +3.73 [+2.33, +5.10] | 0.0001 | 0.0021 | +0.84 |
| 300 | Worst impact speed (km/h) | Random | +4.47 [+3.50, +5.48] | 9.3e-09 | 4e-07 | +0.99 |
| 300 | Violating simulations | Random | +85.30 [+81.57, +89.07] | 1.7e-06 | 6.8e-05 | +1.00 |
| 300 | Collisions | Random | +70.57 [+65.97, +75.20] | 1.7e-06 | 6.8e-05 | +1.00 |
| 300 | Simulations to first failure | Random | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 300 | Distinct failure categories | CMA-ES | +8.77 [+6.73, +10.70] | 6.2e-06 | 0.00015 | +0.94 |
| 300 | Worst impact speed (km/h) | CMA-ES | -1.11 [-1.68, -0.54] | 0.00087 | 0.015 | -0.67 |
| 300 | Violating simulations | CMA-ES | -68.07 [-78.47, -56.03] | 2.9e-06 | 8e-05 | -0.98 |
| 300 | Collisions | CMA-ES | -99.97 [-112.67, -85.90] | 1.9e-06 | 6.8e-05 | -1.00 |
| 300 | Simulations to first failure | CMA-ES | -7.93 [-15.63, -1.87] | 0.021 | 0.27 | -0.58 |
| 300 | Distinct failure categories | Archive-guided CMA-ES | +4.77 [+2.83, +6.53] | 0.00021 | 0.0042 | +0.77 |
| 300 | Worst impact speed (km/h) | Archive-guided CMA-ES | -0.56 [-1.18, +0.04] | 0.092 | 0.48 | -0.35 |
| 300 | Violating simulations | Archive-guided CMA-ES | -57.57 [-68.70, -44.70] | 5.2e-06 | 0.00014 | -0.95 |
| 300 | Collisions | Archive-guided CMA-ES | -78.53 [-92.03, -63.93] | 2.3e-06 | 6.8e-05 | -0.99 |
| 300 | Simulations to first failure | Archive-guided CMA-ES | -7.93 [-15.70, -1.97] | 0.021 | 0.27 | -0.58 |
| 1000 | Distinct failure categories | Random | +4.13 [+3.47, +4.83] | 1.6e-06 | 6.7e-05 | +1.00 |
| 1000 | Worst impact speed (km/h) | Random | +3.81 [+3.26, +4.34] | 1.9e-09 | 8.4e-08 | +1.00 |
| 1000 | Violating simulations | Random | +268.37 [+261.30, +275.37] | 1.7e-06 | 6.8e-05 | +1.00 |
| 1000 | Collisions | Random | +216.83 [+210.73, +223.00] | 1.7e-06 | 6.8e-05 | +1.00 |
| 1000 | Simulations to first failure | Random | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 1000 | Distinct failure categories | CMA-ES | +10.40 [+9.23, +11.50] | 1.7e-06 | 6.8e-05 | +1.00 |
| 1000 | Worst impact speed (km/h) | CMA-ES | -0.91 [-1.22, -0.60] | 8e-06 | 0.00019 | -0.85 |
| 1000 | Violating simulations | CMA-ES | -275.20 [-291.27, -259.07] | 1.7e-06 | 6.8e-05 | -1.00 |
| 1000 | Collisions | CMA-ES | -399.17 [-419.93, -378.40] | 1.7e-06 | 6.8e-05 | -1.00 |
| 1000 | Simulations to first failure | CMA-ES | -7.93 [-15.77, -1.93] | 0.021 | 0.27 | -0.58 |
| 1000 | Distinct failure categories | Archive-guided CMA-ES | +5.63 [+4.37, +6.97] | 3.2e-06 | 8.7e-05 | +0.99 |
| 1000 | Worst impact speed (km/h) | Archive-guided CMA-ES | -0.90 [-1.22, -0.59] | 1.1e-05 | 0.00024 | -0.84 |
| 1000 | Violating simulations | Archive-guided CMA-ES | -285.43 [-300.23, -269.33] | 1.7e-06 | 6.8e-05 | -1.00 |
| 1000 | Collisions | Archive-guided CMA-ES | -391.57 [-410.03, -371.80] | 1.7e-06 | 6.8e-05 | -1.00 |
| 1000 | Simulations to first failure | Archive-guided CMA-ES | -7.93 [-15.90, -2.00] | 0.021 | 0.27 | -0.58 |
