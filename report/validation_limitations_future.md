# Validation of Discovered Failures

## Why not CARLA

The plan was to replay a sample of discovered failures in CARLA [Dosovitskiy et al.
2017] and compare outcomes. CARLA's packaged releases target Linux and Windows with
a dedicated GPU. The machine available for this task is an Apple Silicon Mac without
one. CARLA was marked optional for the project, so we followed the fallback plan:
validate the failures inside our own simulator as thoroughly as possible, and leave a
concrete CARLA port as future work (below).

What follows therefore checks that the failures are **real behaviours of our model,
correctly computed and correctly explained**. It does not check that they would occur
in a real vehicle or in a high-fidelity simulator.

## What we checked

One command selects the cases, validates them, and renders the demo video:

```bash
python -m aeb_falsification.validation_demo --output-dir experiment_results/validation_demo
```

**Case selection.** The failures come from the frozen final runs at 1000 simulations
(`experiment_results/final/runs/budget_1000/failures.json`, 3,363 archived failures
over all methods and seeds 2000–2029). Each failure is grouped by its failure type
and its counterfactual cause (Experiments, "Failure causes"). From each group we take
the most severe failure. 15 (type, cause) groups occur. We use 10 of them, chosen to
cover every cause and every failure type, and together they hold 97% of all archived
failures. The three safe cases are the closest safe calls among 2,000 random
scenarios (seeds 9000–10999, used nowhere else): one in good conditions, one on low
friction, and one with a late, noisy sensor.

**Three checks per case:**

1. **Replay.** The saved scenario, including its noise seed, is re-simulated and
   must reproduce the saved outcome exactly. Every one of the 3,363 final failures
   replays, not just the selected ones (`python -m aeb_falsification.replay`).
2. **Counterfactual.** The scenario is re-simulated with its cause removed: friction
   set to 1.0, delay to 0 s, or noise to 0 m. It must become safe.
3. **Hand calculation.** Once emergency braking starts it stays on while the car is
   closing, at a constant $a = 8\mu$ m/s². With gap $g$ and closing speed $c$ at that
   moment, plain kinematics gives the closest gap $g - c^2/2a$, or, if that is not
   positive, contact at ego speed $\sqrt{c^2 - 2ag} + v_p$. This uses none of the
   simulator's integration code, so it independently checks the numbers the
   simulator reports.

## Results

| Case | Failure | Cause | Ego speed, gap, μ, delay, noise | Outcome | Cause removed |
|---|---|---|---|---|---|
| F1 | Collision | Low friction | 72 km/h, 59.7 m, 0.35, 0.50 s, 0.82 m | 48.2 km/h impact | safe, 6.6 m |
| F2 | Collision | Sensor delay | 64 km/h, 25.9 m, 0.75, 0.45 s, 0.28 m | 19.8 km/h impact | safe, 3.5 m |
| F3 | Collision | Friction + delay | 43 km/h, 46.8 m, 0.42, 0.38 s, 0.09 m | 18.0 km/h impact | safe, 8.0 m |
| F4 | Collision | Other combination | 72 km/h, 35.5 m, 0.62, 0.50 s, 0.72 m | 39.4 km/h impact | safe, 7.5 m (all three removed) |
| F5 | Separation | Low friction | 66 km/h, 78.3 m, 0.52, 0.11 s, 0.58 m | min gap 0.00 m | safe, 8.6 m |
| F6 | Separation | Friction + delay | 43 km/h, 77.1 m, 0.50, 0.25 s, 0.42 m | min gap 0.00 m | safe, 8.4 m |
| F7 | Separation | Sensor delay | 60 km/h, 24.9 m, 0.79, 0.42 s, 0.44 m | min gap 0.01 m | safe, 4.0 m |
| F8 | TTC | Friction + delay | 68 km/h, 31.8 m, 0.91, 0.33 s, 0.13 m | min TTC 0.75 s | safe, TTC 1.00 s |
| F9 | TTC | Sensor delay | 68 km/h, 34.8 m, 1.00, 0.47 s, 0.25 m | min TTC 0.71 s | safe, TTC 1.35 s |
| F10 | TTC | Sensor noise | 72 km/h, 28.4 m, 0.95, 0.31 s, 0.86 m | min TTC 0.78 s | safe, TTC 1.05 s |
| S1 | – | – | 66 km/h, 28.0 m, 0.89, 0.13 s, 0.28 m | safe, 4.9 m | – |
| S2 | – | – | 37 km/h, 34.9 m, 0.36, 0.08 s, 0.69 m | safe, 2.03 m | – |
| S3 | – | – | 59 km/h, 51.6 m, 0.62, 0.31 s, 0.70 m | safe, 2.52 m | – |

Full table, per-case explanations and plots: `experiment_results/validation_demo/`
(`cases.md`, `case_*.png`).

- **All 10 failures replay exactly, and all become safe once their cause is
  removed.** The 3 safe cases stay safe, two of them within 0.6 m of the 2 m limit.
- **The hand calculation agrees with the simulator in all 13 cases.** Collision
  speeds agree to floating-point precision and closest gaps to within 2 mm. The same holds for the
  counterfactual runs. Within its assumptions, the simulator's integration and
  contact detection are therefore correct.

## Explaining the failures and the differences

The hand calculation also shows *how* each cause produces its failure:

1. **Low friction: braking too weak, not too late.** In F1, F3, F5 and F6, emergency
   braking starts once the gap is 9–16 m. At μ = 0.35–0.52 it then delivers only
   2.8–4.2 m/s², and the hand calculation shows that contact, or a gap of about 0 m,
   is unavoidable from that point. With dry-road friction the same controller never needs emergency
   braking: its 4 m/s² warning brake alone keeps 6.6–8.6 m. The controller's TTC
   thresholds assume dry-road deceleration. It has no friction estimate, so on a
   slippery road it brakes at the right time for the wrong road.
2. **Sensor delay: braking too late.** In F2, F7 and F9, emergency braking starts
   0.55–0.70 s later than without delay. At that moment the sensed gap exceeds the
   true gap by 5.4–6.3 m, about the closing speed times the delay. Deceleration is
   the same in both runs; only the start time differs. F2 is a 19.8 km/h collision on a
   fairly good road (μ = 0.75) caused by delay alone.
3. **TTC violations are the mild end.** In F8–F10 the car keeps 2.0–2.3 m, so the
   separation requirement holds, but it is still closing fast inside the last second.
   These cases sit near the requirement boundary. With the cause removed, F8 reaches
   a minimum TTC of 1.00 s (to two decimals) and F10 1.05 s, just meeting the limit.
4. **Sensor noise rarely matters.** F10 is the only noise-only failure among all
   3,363. Noisy high range readings delay the emergency trigger by 0.20 s (four
   samples), and min TTC drops from 1.05 s to 0.78 s. This is consistent with the
   Experiments finding that independent per-sample noise is almost harmless here.
5. **A second approach.** In two counterfactual runs (F4 and S1 with ideal
   conditions) the simulator's closest gap is smaller than the hand calculation, by
   0.85 m and 0.39 m. This is not an error. The car stops 7.8–8.4 m short. The walking
   pedestrian then opens the gap past the 10 m resume distance, braking releases, and
   the car closes in a second time. The hand calculation covers only the first
   approach, and on that approach it agrees to within 2 mm. Both counterfactual runs
   are still safe, but this stop-and-go pattern is a property of the latched
   controller worth noting.

## Demo video

`experiment_results/validation_demo/demo.mp4` (about 3.5 minutes, 1280×720, real
time) plays all 13 cases. For each case it shows a top-down view of the replayed
failure and, below it, the same scenario with the cause removed:

- the car is coloured by controller mode;
- a ring marks where the sensor places the pedestrian, so delay and noise are
  visible;
- the true and sensed gaps are plotted live;
- a closing caption gives the hand-calculated outcome.

Rerunning the command above regenerates it. If ffmpeg is unavailable it writes a GIF
instead.

# Limitations

**Model fidelity.**

- *Geometry.* The simulator is one-dimensional. The pedestrian walks along the lane
  ahead of the car; crossing pedestrians, lateral offsets and occlusion are not
  modelled. The car is a point, and "collision" means the gap reaches 0 m.
- *Friction.* Friction scales the commanded deceleration linearly. There is no tyre
  model, ABS, load transfer or wheel slip.
- *Actuation.* The commanded deceleration applies immediately, with no actuator
  lag, jerk limit or brake-pressure build-up. Real brake systems typically need a
  few tenths of a second to reach full deceleration. That would make the marginal
  TTC failures (F8–F10) worse and could create new ones.
- *Sensing.* We model range measurements, not perception. Noise is independent
  Gaussian per sample, and there are no missed detections, false positives or
  correlated errors. This is why the "missed detection" failure mode barely appears.
  Ego and pedestrian speeds are assumed known exactly.

**Validation.** The checks above show that failures are reproducible, correctly
computed and correctly attributed *within the model*. They are not evidence that the
same failures occur in CARLA or on a vehicle. The hand calculation shares the model's
assumptions, so it can catch implementation errors but not modelling errors.

**Methodology.**

- Coverage depends on the archive grid. Cause labels are one-at-a-time
  counterfactuals (see Experiments, Threats to validity).
- The searched space is fixed by our bounds, for example speeds of 8–20 m/s and
  delays up to 0.5 s. Failures outside it, such as at highway speeds, are not
  explored.
- Every searched scenario is avoidable by ideal braking. This removes trivially
  unavoidable cases, but it also means we never test how the controller degrades
  when a crash cannot be avoided.

**Controller under test.** The AEB controller is a simple two-stage TTC rule written
for this project, not a production algorithm. The failure modes we find, mainly
missing friction adaptation, are properties of this controller.

# Future Work

**CARLA validation.** A GPU machine would allow the planned port. We would do it in
two steps so that each difference can be attributed to one cause:

1. *Dynamics only.* Run CARLA in synchronous mode with a fixed 0.05 s step. Spawn the
   ego vehicle at the saved speed and a walker at the saved gap, walking along the
   lane at the saved speed. Set road friction through the vehicle's tyre friction (or
   a friction trigger volume). Feed our ported controller the *ground-truth* gap from
   actor positions, with our delay and noise models applied, and map its acceleration
   command to throttle and brake. Any difference from our simulator is then due to
   vehicle dynamics: tyre model, brake build-up, and the vehicle's bounding box.
2. *Perception.* Replace ground truth with CARLA's radar or obstacle sensor. Any
   further difference is due to sensing: missed detections, multipath, occlusion.

The selected cases (`cases.json` holds every scenario parameter and its seed) are
the natural first test set. Our predictions are:

- The friction-dominated collisions (F1, F3–F6) should transfer, because they fail
  by a wide margin.
- The marginal TTC cases (F8–F10) are most likely to change, in either direction,
  because they sit within 0.3 s of the limit.
- Brake build-up should make the delay failures (F2, F7, F9) more severe.

**Search on the high-fidelity model.** Each CARLA run takes seconds instead of
1.4 ms, so the search itself cannot simply move there. A practical scheme searches
in our simulator and replays only archive representatives in CARLA: one per cell, at
most 44. If the two disagree, a multi-fidelity search could re-weight archive cells.

**Richer scenarios and conditions.** Add crossing pedestrians with lateral motion,
occlusion by parked cars, actuator lag, and correlated sensor faults such as dropouts
and stuck readings. The last would test the "missed detection" failure mode that our
noise model cannot produce.

**Controller improvements, tested with the same pipeline.** The dominant cause,
under-braking on low friction, suggests friction-aware TTC thresholds. The
delay-only failures suggest compensating the measured gap for known latency
(subtracting closing speed × delay). Re-running the falsification on the improved
controller would show whether those failure cells empty out and which new ones
appear. This is the intended use of a diverse failure archive.

**Search.** At budget 100 the archive mutation search outperformed archive-guided
CMA-ES (Experiments). Quality-diversity optimizers designed for this setting, such
as CMA-ME [Fontaine et al. 2020], and descriptors learned from the traces instead of
a hand-made grid are natural next steps.
