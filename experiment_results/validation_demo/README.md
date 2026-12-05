# Validation cases and demo video (Task 3, simulator-based)

Ten saved failures from the frozen final runs (`../final/runs/budget_1000/failures.json`):
the most severe one for each (failure type, cause) pair, covering every cause and
failure type and 97% of the 3,363 archived failures. Also three safe near misses
from random scenarios (seeds 9000–10999). CARLA was not run; see
`report/validation_limitations_future.md`. Regenerate with:

```bash
python -m aeb_falsification.validation_demo --output-dir experiment_results/validation_demo
```

- `cases.md`: table and one explanation per case
- `cases.json`: every scenario (with noise seed), outcome, cause, hand check and counterfactual
- `case_*.png`: gap, speed and command over time, as found against cause removed
- `demo.mp4`: animated demo of all 13 cases (about 3.5 min, real time)

Every failure replays exactly and becomes safe once its cause is removed. The
kinematic hand calculation from the start of emergency braking agrees with the
simulator in all 13 cases.
