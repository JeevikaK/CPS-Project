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

## Interactive 2D viewer

Download [viewer/index.html](viewer/index.html) and open it in your browser.
It works offline as a single file. GitHub shows its source, so download the file
rather than using the GitHub preview.

- Choose **Category → Testing method → Example**.
- Categories: Safe encounters, Collisions, Unsafe separation, and Unsafe TTC.
- Play/Pause, reset, step through samples, or drag the time slider.
- Watch live speed, separation, TTC, and braking mode.
- Expand **Scenario details and filters** or **Distance chart** when needed.

There are 37 actual simulated trajectories: 36 verified failure replays and a safe
evaluation reconstructed from a final random-testing run. The point positions
define contact; silhouettes are illustrative. Collision states freeze after contact.

Rebuild the viewer from the final results:

```bash
python -m aeb_falsification.viewer
```

See [viewer instructions](viewer/README.md) for details.

## Replay

![AEB simulation replay](experiment_results/final/replay.gif)

[Open the replay separately](experiment_results/final/replay.gif)

## Validation and demo

- 86 automated Python tests pass, plus viewer control checks.
- 7,492 saved failures replayed with zero mismatches.
- [Replay video](experiment_results/final/replay.gif)
- [Final results](experiment_results/final/)
- [Methods](report/method.md)
- [Experiments and analysis](report/experiments_results.md)
- [Validation cases and demo video](experiment_results/validation_demo/) (10 representative failures and 3 safe cases: replayed, cause removed, checked by hand)
- [Related work](report/related_work.md) · [Validation, limitations and future work](report/validation_limitations_future.md)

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
node tests/viewer-controls.cjs
python -m aeb_falsification.final_results
python -m aeb_falsification.validation_demo --output-dir experiment_results/validation_demo
```

To regenerate the replay:

```bash
python -m aeb_falsification.visual_replay \
  --failures experiment_results/final/runs/budget_100/failures.json \
  --output experiment_results/final/replay.gif
```

## Scope

The simulator, search methods, archive, experiments, replay, analysis, and interactive 2D viewer are implemented. The validation cases were also replayed in CARLA 0.9.15 with calibrated vehicle dynamics ([results](experiment_results/carla_replay/results.md)): every delay- or noise-driven failure still violates a requirement (with different severity), while three of the four friction-driven failures become safe, because our simulator scales every brake command by friction instead of capping deceleration at μ·g. Rerun with `python -m aeb_falsification.carla_replay --port <port>` against a CARLA server.
