# Archive ablation (300 simulations per arm, 30 seeds: 6000–6029)

## Noise seed: `per_evaluation`

| Arm | Failure categories (mean ± SD) | Worst impact (km/h) | Collisions / run | Restarts | Archive-seeded | Failures that survive reseeding |
|---|---:|---:|---:|---:|---:|---:|
| Random (reference) | 21.8 ± 1.9 | 40.8 | 67.1 | 0.0 | 0.0 | 95% |
| Archive mutation search (reference) | 26.1 ± 2.5 | 45.5 | 140.7 | 0.0 | 0.0 | 96% |
| CMA-ES, no stall restarts | 12.0 ± 2.9 | 47.1 | 276.3 | 0.0 | 0.0 | 96% |
| CMA-ES (no archive) | 14.8 ± 3.3 | 46.8 | 264.4 | 0.6 | 0.0 | 96% |
| + archive novelty fitness | 19.1 ± 5.3 | 45.9 | 226.1 | 1.5 | 0.0 | 96% |
| + archive restarts | 14.5 ± 3.2 | 46.7 | 268.1 | 0.7 | 0.5 | 95% |
| + both (archive-guided CMA-ES) | 18.0 ± 5.7 | 45.7 | 237.4 | 1.6 | 1.1 | 97% |

Paired difference against plain CMA-ES (95% bootstrap CI; Holm-corrected p):

| Arm | Δ categories | Δ worst impact (km/h) |
|---|---|---|
| Random (reference) | +7.0 [+5.8, +8.2], p=0.0003 | -6.0 [-6.7, -5.2], p=0.0003 |
| Archive mutation search (reference) | +11.2 [+9.9, +12.5], p=0.0003 | -1.3 [-1.7, -0.9], p=0.0003 |
| CMA-ES, no stall restarts | -2.9 [-4.4, -1.5], p=0.0004 | +0.2 [+0.1, +0.4], p=0.0069 |
| + archive novelty fitness | +4.2 [+1.8, +6.6], p=0.0066 | -0.9 [-1.5, -0.3], p=0.02 |
| + archive restarts | -0.3 [-1.8, +1.0], p=0.72 | -0.1 [-0.3, +0.1], p=0.5 |
| + both (archive-guided CMA-ES) | +3.2 [+0.7, +5.7], p=0.044 | -1.1 [-1.5, -0.6], p=0.0012 |

Categories are failure-only archive cells (outcome × severity bin × friction × sensor region). Impact is ego speed at contact; 0 when a run has no collision. Reseeding re-simulates each archived worst failure with 5 fresh noise seeds.
