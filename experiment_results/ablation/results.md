# Archive ablation (100 simulations per arm, 30 seeds: 6000–6029)

## Noise seed: `per_evaluation`

| Arm | Failure categories (mean ± SD) | Worst impact (km/h) | Collisions / run | Restarts | Archive-seeded | Failures that survive reseeding |
|---|---:|---:|---:|---:|---:|---:|
| Random (reference) | 14.0 ± 2.0 | 37.7 | 21.3 | 0.0 | 0.0 | 94% |
| Archive mutation search (reference) | 15.9 ± 2.8 | 44.2 | 49.3 | 0.0 | 0.0 | 95% |
| CMA-ES, no stall restarts | 11.4 ± 2.6 | 44.3 | 76.9 | 0.0 | 0.0 | 96% |
| CMA-ES (no archive) | 11.5 ± 2.4 | 44.3 | 77.0 | 0.1 | 0.0 | 96% |
| + archive novelty fitness | 13.9 ± 3.5 | 42.6 | 59.9 | 0.6 | 0.0 | 96% |
| + archive restarts | 11.5 ± 2.5 | 43.9 | 76.5 | 0.1 | 0.1 | 95% |
| + both (archive-guided CMA-ES) | 13.8 ± 3.9 | 42.3 | 62.9 | 0.7 | 0.5 | 96% |

Paired difference against plain CMA-ES (95% bootstrap CI; Holm-corrected p):

| Arm | Δ categories | Δ worst impact (km/h) |
|---|---|---|
| Random (reference) | +2.5 [+1.3, +3.6], p=0.0025 | -6.6 [-7.8, -5.4], p=0.0003 |
| Archive mutation search (reference) | +4.4 [+3.2, +5.5], p=0.0003 | -0.2 [-1.1, +0.8], p=1 |
| CMA-ES, no stall restarts | -0.2 [-0.5, +0.0], p=1 | -0.0 [-0.2, +0.1], p=1 |
| + archive novelty fitness | +2.3 [+1.0, +3.7], p=0.0068 | -1.7 [-3.0, -0.5], p=0.045 |
| + archive restarts | -0.0 [-0.3, +0.2], p=1 | -0.4 [-1.3, +0.0], p=1 |
| + both (archive-guided CMA-ES) | +2.2 [+0.6, +3.9], p=0.047 | -2.0 [-3.4, -0.7], p=0.024 |

## Noise seed: `fixed`

| Arm | Failure categories (mean ± SD) | Worst impact (km/h) | Collisions / run | Restarts | Archive-seeded | Failures that survive reseeding |
|---|---:|---:|---:|---:|---:|---:|
| Random (reference) | 14.2 ± 2.1 | 37.7 | 20.8 | 0.0 | 0.0 | 95% |
| Archive mutation search (reference) | 16.4 ± 2.2 | 44.0 | 48.5 | 0.0 | 0.0 | 96% |
| CMA-ES, no stall restarts | 10.6 ± 2.5 | 44.3 | 76.3 | 0.0 | 0.0 | 95% |
| CMA-ES (no archive) | 10.6 ± 2.5 | 44.3 | 76.5 | 0.1 | 0.0 | 95% |
| + archive novelty fitness | 13.4 ± 4.1 | 43.2 | 61.7 | 0.5 | 0.0 | 97% |
| + archive restarts | 10.6 ± 2.6 | 44.3 | 76.2 | 0.1 | 0.0 | 95% |
| + both (archive-guided CMA-ES) | 13.5 ± 4.5 | 43.0 | 64.4 | 0.6 | 0.4 | 97% |

Paired difference against plain CMA-ES (95% bootstrap CI; Holm-corrected p):

| Arm | Δ categories | Δ worst impact (km/h) |
|---|---|---|
| Random (reference) | +3.6 [+2.4, +4.8], p=0.0003 | -6.7 [-7.9, -5.4], p=0.0003 |
| Archive mutation search (reference) | +5.8 [+4.8, +6.9], p=0.0003 | -0.3 [-1.1, +0.4], p=1 |
| CMA-ES, no stall restarts | +0.0 [+0.0, +0.1], p=1 | -0.0 [-0.1, +0.0], p=1 |
| + archive novelty fitness | +2.8 [+1.5, +4.2], p=0.0006 | -1.2 [-2.1, -0.3], p=0.071 |
| + archive restarts | +0.0 [-0.1, +0.1], p=1 | -0.1 [-0.2, +0.0], p=1 |
| + both (archive-guided CMA-ES) | +2.9 [+1.5, +4.5], p=0.0027 | -1.3 [-2.4, -0.4], p=0.071 |

Categories are failure-only archive cells (outcome × severity bin × friction × sensor region). Impact is ego speed at contact; 0 when a run has no collision. Reseeding re-simulates each archived worst failure with 5 fresh noise seeds.
