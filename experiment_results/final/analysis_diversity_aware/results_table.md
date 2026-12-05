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

## Paired comparisons: Diversity-aware minus each other method

Wilcoxon signed-rank, two-sided, paired by seed. Holm correction across
all 45 tests. Effect size = matched-pairs rank-biserial r.

| Budget | Metric | vs | Mean difference [95% CI] | p | p (Holm) | r |
|---:|---|---|---:|---:|---:|---:|
| 100 | Distinct failure categories | Random | +2.57 [+1.43, +3.73] | 0.00053 | 0.0079 | +0.77 |
| 100 | Worst impact speed (km/h) | Random | +4.74 [+3.59, +5.94] | 5.6e-09 | 2.4e-07 | +0.99 |
| 100 | Violating simulations | Random | +27.00 [+24.57, +29.47] | 1.7e-06 | 6.7e-05 | +1.00 |
| 100 | Collisions | Random | +24.33 [+21.47, +27.30] | 1.7e-06 | 6.7e-05 | +1.00 |
| 100 | Simulations to first failure | Random | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 100 | Distinct failure categories | CMA-ES | +4.90 [+3.70, +6.10] | 4.7e-06 | 0.0001 | +0.95 |
| 100 | Worst impact speed (km/h) | CMA-ES | -1.67 [-2.49, -0.84] | 0.00042 | 0.0067 | -0.70 |
| 100 | Violating simulations | CMA-ES | -17.07 [-22.47, -11.07] | 7.8e-05 | 0.0015 | -0.83 |
| 100 | Collisions | CMA-ES | -23.63 [-30.00, -17.03] | 1.3e-05 | 0.00027 | -0.91 |
| 100 | Simulations to first failure | CMA-ES | -4.30 [-7.80, -1.10] | 0.022 | 0.22 | -0.57 |
| 100 | Distinct failure categories | Archive-guided CMA-ES | +2.13 [+0.73, +3.57] | 0.013 | 0.16 | +0.52 |
| 100 | Worst impact speed (km/h) | Archive-guided CMA-ES | +0.59 [-0.62, +1.89] | 0.7 | 1 | +0.08 |
| 100 | Violating simulations | Archive-guided CMA-ES | -10.57 [-15.80, -5.07] | 0.0012 | 0.017 | -0.68 |
| 100 | Collisions | Archive-guided CMA-ES | -11.20 [-16.63, -5.57] | 0.0016 | 0.021 | -0.66 |
| 100 | Simulations to first failure | Archive-guided CMA-ES | -4.30 [-7.83, -1.13] | 0.022 | 0.22 | -0.57 |
| 300 | Distinct failure categories | Random | +3.73 [+2.33, +5.10] | 0.0001 | 0.0018 | +0.84 |
| 300 | Worst impact speed (km/h) | Random | +4.47 [+3.50, +5.48] | 9.3e-09 | 3.9e-07 | +0.99 |
| 300 | Violating simulations | Random | +85.30 [+81.57, +89.07] | 1.7e-06 | 6.7e-05 | +1.00 |
| 300 | Collisions | Random | +70.57 [+65.97, +75.20] | 1.7e-06 | 6.7e-05 | +1.00 |
| 300 | Simulations to first failure | Random | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 300 | Distinct failure categories | CMA-ES | +10.87 [+8.97, +12.60] | 2.8e-06 | 6.9e-05 | +1.00 |
| 300 | Worst impact speed (km/h) | CMA-ES | -1.55 [-2.16, -0.92] | 5.6e-05 | 0.0011 | -0.78 |
| 300 | Violating simulations | CMA-ES | -80.30 [-87.80, -72.10] | 1.7e-06 | 6.7e-05 | -1.00 |
| 300 | Collisions | CMA-ES | -115.90 [-125.73, -105.73] | 1.7e-06 | 6.7e-05 | -1.00 |
| 300 | Simulations to first failure | CMA-ES | -4.30 [-7.93, -1.03] | 0.022 | 0.22 | -0.57 |
| 300 | Distinct failure categories | Archive-guided CMA-ES | +5.23 [+3.13, +7.17] | 0.00015 | 0.0026 | +0.82 |
| 300 | Worst impact speed (km/h) | Archive-guided CMA-ES | -0.74 [-1.27, -0.17] | 0.014 | 0.16 | -0.51 |
| 300 | Violating simulations | Archive-guided CMA-ES | -66.20 [-75.23, -56.87] | 1.7e-06 | 6.7e-05 | -1.00 |
| 300 | Collisions | Archive-guided CMA-ES | -85.93 [-98.27, -73.30] | 1.9e-06 | 6.7e-05 | -1.00 |
| 300 | Simulations to first failure | Archive-guided CMA-ES | -4.30 [-8.00, -1.13] | 0.022 | 0.22 | -0.57 |
| 1000 | Distinct failure categories | Random | +4.13 [+3.47, +4.83] | 1.6e-06 | 6.5e-05 | +1.00 |
| 1000 | Worst impact speed (km/h) | Random | +3.81 [+3.26, +4.34] | 1.9e-09 | 8.4e-08 | +1.00 |
| 1000 | Violating simulations | Random | +268.37 [+261.30, +275.37] | 1.7e-06 | 6.7e-05 | +1.00 |
| 1000 | Collisions | Random | +216.83 [+210.73, +223.00] | 1.7e-06 | 6.7e-05 | +1.00 |
| 1000 | Simulations to first failure | Random | +0.00 [+0.00, +0.00] | 1 | 1 | +0.00 |
| 1000 | Distinct failure categories | CMA-ES | +9.90 [+8.57, +11.23] | 1.7e-06 | 6.7e-05 | +1.00 |
| 1000 | Worst impact speed (km/h) | CMA-ES | -1.17 [-1.52, -0.82] | 2.8e-06 | 6.9e-05 | -0.88 |
| 1000 | Violating simulations | CMA-ES | -300.83 [-312.07, -288.53] | 1.7e-06 | 6.7e-05 | -1.00 |
| 1000 | Collisions | CMA-ES | -432.30 [-447.77, -415.13] | 1.7e-06 | 6.7e-05 | -1.00 |
| 1000 | Simulations to first failure | CMA-ES | -4.30 [-7.93, -1.10] | 0.022 | 0.22 | -0.57 |
| 1000 | Distinct failure categories | Archive-guided CMA-ES | +6.80 [+5.43, +8.23] | 1.7e-06 | 6.7e-05 | +1.00 |
| 1000 | Worst impact speed (km/h) | Archive-guided CMA-ES | -1.04 [-1.37, -0.72] | 3.2e-06 | 7.5e-05 | -0.88 |
| 1000 | Violating simulations | Archive-guided CMA-ES | -301.73 [-315.87, -286.63] | 1.7e-06 | 6.7e-05 | -1.00 |
| 1000 | Collisions | Archive-guided CMA-ES | -415.90 [-434.90, -396.03] | 1.9e-09 | 8.4e-08 | -1.00 |
| 1000 | Simulations to first failure | Archive-guided CMA-ES | -4.30 [-7.97, -1.10] | 0.022 | 0.22 | -0.57 |
