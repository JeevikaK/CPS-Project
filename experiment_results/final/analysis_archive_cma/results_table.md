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

## Paired comparisons: Archive-guided CMA-ES minus each other method

Wilcoxon signed-rank, two-sided, paired by seed. Holm correction across
all 45 tests. Effect size = matched-pairs rank-biserial r.

| Budget | Metric | vs | Mean difference [95% CI] | p | p (Holm) | r |
|---:|---|---|---:|---:|---:|---:|
| 100 | Distinct failure categories | Random | -0.57 [-2.27, +1.07] | 0.67 | 1 | -0.09 |
| 100 | Worst impact speed (km/h) | Random | +3.78 [+1.54, +5.54] | 0.00014 | 0.0043 | +0.75 |
| 100 | Violating simulations | Random | +33.83 [+26.17, +40.70] | 5.2e-06 | 0.00018 | +0.95 |
| 100 | Collisions | Random | +33.57 [+26.07, +40.47] | 4.1e-06 | 0.00014 | +0.96 |
| 100 | Simulations to first failure | Random | +7.93 [+1.97, +15.77] | 0.021 | 0.41 | +0.58 |
| 100 | Distinct failure categories | CMA-ES | +1.87 [+0.57, +3.13] | 0.011 | 0.25 | +0.55 |
| 100 | Worst impact speed (km/h) | CMA-ES | -1.47 [-2.61, -0.40] | 0.0056 | 0.13 | -0.58 |
| 100 | Violating simulations | CMA-ES | -6.47 [-10.30, -3.07] | 0.0021 | 0.056 | -0.67 |
| 100 | Collisions | CMA-ES | -10.90 [-15.60, -6.47] | 0.00017 | 0.005 | -0.81 |
| 100 | Simulations to first failure | CMA-ES | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 100 | Distinct failure categories | Diversity-aware | -3.13 [-4.93, -1.43] | 0.0035 | 0.09 | -0.63 |
| 100 | Worst impact speed (km/h) | Diversity-aware | -0.96 [-3.13, +0.92] | 1 | 1 | +0.00 |
| 100 | Violating simulations | Diversity-aware | +6.83 [-0.97, +13.77] | 0.03 | 0.42 | +0.45 |
| 100 | Collisions | Diversity-aware | +9.23 [+1.80, +16.37] | 0.016 | 0.35 | +0.50 |
| 100 | Simulations to first failure | Diversity-aware | +7.93 [+1.90, +15.80] | 0.021 | 0.41 | +0.58 |
| 300 | Distinct failure categories | Random | -1.03 [-3.03, +1.03] | 0.31 | 1 | -0.22 |
| 300 | Worst impact speed (km/h) | Random | +5.03 [+4.07, +5.96] | 9.3e-09 | 4.1e-07 | +0.99 |
| 300 | Violating simulations | Random | +142.87 [+130.23, +154.43] | 1.7e-06 | 7.4e-05 | +1.00 |
| 300 | Collisions | Random | +149.10 [+134.37, +162.90] | 1.7e-06 | 7.4e-05 | +1.00 |
| 300 | Simulations to first failure | Random | +7.93 [+2.00, +15.80] | 0.021 | 0.41 | +0.58 |
| 300 | Distinct failure categories | CMA-ES | +4.00 [+1.70, +6.27] | 0.0046 | 0.11 | +0.60 |
| 300 | Worst impact speed (km/h) | CMA-ES | -0.55 [-1.08, -0.04] | 0.073 | 0.89 | -0.38 |
| 300 | Violating simulations | CMA-ES | -10.50 [-23.23, +2.57] | 0.079 | 0.89 | -0.37 |
| 300 | Collisions | CMA-ES | -21.43 [-38.63, -4.43] | 0.018 | 0.39 | -0.50 |
| 300 | Simulations to first failure | CMA-ES | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 300 | Distinct failure categories | Diversity-aware | -4.77 [-6.53, -2.83] | 0.00021 | 0.0058 | -0.77 |
| 300 | Worst impact speed (km/h) | Diversity-aware | +0.56 [-0.04, +1.18] | 0.092 | 0.92 | +0.35 |
| 300 | Violating simulations | Diversity-aware | +57.57 [+44.70, +68.70] | 5.2e-06 | 0.00018 | +0.95 |
| 300 | Collisions | Diversity-aware | +78.53 [+63.93, +92.03] | 2.3e-06 | 8.7e-05 | +0.99 |
| 300 | Simulations to first failure | Diversity-aware | +7.93 [+1.97, +15.70] | 0.021 | 0.41 | +0.58 |
| 1000 | Distinct failure categories | Random | -1.50 [-2.93, -0.10] | 0.068 | 0.89 | -0.42 |
| 1000 | Worst impact speed (km/h) | Random | +4.71 [+4.26, +5.17] | 1.9e-09 | 8.4e-08 | +1.00 |
| 1000 | Violating simulations | Random | +553.80 [+538.50, +567.63] | 1.7e-06 | 7.4e-05 | +1.00 |
| 1000 | Collisions | Random | +608.40 [+590.23, +625.40] | 1.7e-06 | 7.4e-05 | +1.00 |
| 1000 | Simulations to first failure | Random | +7.93 [+2.10, +15.67] | 0.021 | 0.41 | +0.58 |
| 1000 | Distinct failure categories | CMA-ES | +4.77 [+2.97, +6.47] | 0.00014 | 0.0043 | +0.80 |
| 1000 | Worst impact speed (km/h) | CMA-ES | -0.01 [-0.20, +0.17] | 0.69 | 1 | +0.09 |
| 1000 | Violating simulations | CMA-ES | +10.23 [-7.77, +28.83] | 0.42 | 1 | +0.17 |
| 1000 | Collisions | CMA-ES | -7.60 [-30.77, +16.20] | 0.54 | 1 | -0.13 |
| 1000 | Simulations to first failure | CMA-ES | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 1000 | Distinct failure categories | Diversity-aware | -5.63 [-6.97, -4.37] | 3.2e-06 | 0.00012 | -0.99 |
| 1000 | Worst impact speed (km/h) | Diversity-aware | +0.90 [+0.59, +1.22] | 1.1e-05 | 0.00034 | +0.84 |
| 1000 | Violating simulations | Diversity-aware | +285.43 [+269.33, +300.23] | 1.7e-06 | 7.4e-05 | +1.00 |
| 1000 | Collisions | Diversity-aware | +391.57 [+371.80, +410.03] | 1.7e-06 | 7.4e-05 | +1.00 |
| 1000 | Simulations to first failure | Diversity-aware | +7.93 [+2.00, +15.90] | 0.021 | 0.41 | +0.58 |
