# Diversity-Aware AEB Falsification

This project tests an autonomous emergency braking (AEB) system with four methods:

- Random testing
- CMA-ES
- Archive mutation
- Archive-guided CMA-ES

The current simulator is a reproducible one-dimensional vehicle/pedestrian model. CARLA is not required.

## Results

Final experiments used 30 seeds and budgets of 100, 300, and 1,000 simulations.

At budget 1,000:

| Method | Failure coverage | Worst impact speed |
|---|---:|---:|
| Random | 29.1 | 42.6 km/h |
| CMA-ES | 23.3 | 47.6 km/h |
| Archive mutation | **33.2** | 46.4 km/h |
| Archive-guided CMA-ES | 26.4 | 47.4 km/h |

Archive mutation found the widest range of failures. CMA-ES found the most severe collisions.

![Results overview](experiment_results/final/overview.png)

## Replay

![AEB simulation replay](experiment_results/final/replay.gif)

[Open the replay separately](experiment_results/final/replay.gif)

## Validation and demo

- 83 automated tests pass.
- 7,492 saved failures replayed with zero mismatches.
- [Replay video](experiment_results/final/replay.gif)
- [Final results](experiment_results/final/)
- [Methods](report/method.md)
- [Experiments and analysis](report/experiments_results.md)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python -m aeb_falsification \
  --scenario aeb_falsification/example_scenario.json

python -m unittest discover -s tests -v
python -m aeb_falsification.final_results
```

To regenerate the replay:

```bash
python -m aeb_falsification.visual_replay \
  --failures experiment_results/final/runs/budget_100/failures.json \
  --output experiment_results/final/replay.gif
```

## Scope

The simulator, search methods, archive, experiments, replay, and analysis are implemented. CARLA integration and a full UI are optional future work.
