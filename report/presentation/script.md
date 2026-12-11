# Video presentation script

Script for the CSCI 513 project video (about 10 minutes). Each slide's speaker notes in the deck hold the same text.
Total: 1464 words, about 10:06 at 145 words per minute. Times are targets.

No speakers are assigned. A natural split is one team member per section.

## Motivation

**Slide 1: Finding many different ways an emergency-braking system fails** (0:00–0:14, 35 words)

Hi, we’re presenting diversity-aware falsification of an autonomous emergency braking system. Instead of searching for the single worst failure, we search for as many different failures as possible, and then explain and check each one.

**Slide 2: The worst failure hides the others** (0:14–1:00, 110 words)

An emergency braking system must brake late enough to avoid false alarms, but early and hard enough not to hit a pedestrian. It depends on things it cannot fully see: the sensor reports the gap late and with noise, and a slippery road weakens the brakes. Standard falsification tools return the single most severe failure. Here, that is a 48 kilometres per hour crash on a slippery road. But our search also found a 20 kilometres per hour crash on a good road, caused only by a sensor that is 0.45 seconds late. That needs a completely different fix. So a test tool should report many different failures, not one.

## Problem

**Slide 3: A closed loop with three imperfections** (1:00–1:41, 98 words)

A car approaches a pedestrian walking ahead in its lane. The controller is a three-mode hybrid automaton. It cruises, applies a warning brake of 4 metres per second squared when its estimated time to collision drops below 3 seconds, and an emergency brake of 8 metres per second squared below 1.5 seconds, held until the gap reopens. A scenario has six parameters. The last three are the imperfections: low friction scales down the braking the car achieves, and the sensor is delayed and noisy. The controller does not know the friction, so its thresholds assume a dry road.

**Slide 4: Three safety requirements, written in STL** (1:41–2:16, 85 words)

We write the safety requirements in Signal Temporal Logic. Globally the gap stays positive, so there is no collision. Globally the gap stays at least 2 metres. And globally the time to collision stays at least one second. Each formula has a robustness value: its sign says whether the trace satisfies the requirement, and its magnitude says by how much. That margin lets an optimizer search toward failures. The time-to-collision limit sits below the controller’s emergency trigger, so correct braking never counts as a failure.

**Slide 5: Maximize distinct failure categories** (2:16–2:51, 86 words)

Formally: we are given the scenario box, the simulator as a black box, the three requirements, and a fixed map from failures to 44 categories. With a budget of N simulations, the falsifier picks scenarios one at a time, seeing each outcome before choosing the next. It maximizes failure coverage: the number of distinct categories its failures reach. Worst crash speed is secondary. Every reported failure must also replay exactly, be avoidable in principle so that the controller is at fault, and come with a cause.

## Approach

**Slide 6: Why counting failures is hard** (2:51–3:29, 90 words)

Why is this hard? First, robustness saturates: every collision scores minus 2, whether at 5 or at 48 kilometres per hour. Second, optimizers collapse: the Covariance Matrix Adaptation Evolution Strategy, a standard optimizer, violates a requirement in 919 of 1,000 simulations, yet finds the fewest categories. Third, a failure is not the controller’s fault if the car starts too close for any controller to stop. Fourth, causes interact, so the category a failure lands in does not say why it happened. Each obstacle needed its own piece of formal reasoning.

**Slide 7: Search, simulate, score, archive** (3:29–3:53, 60 words)

The pipeline: a search method proposes a scenario, the simulator runs it, and the Signal Temporal Logic monitor scores the trace. Failures are filed in a 44-category archive that keeps the most severe failure per category. All methods share the simulator, score and archive, so coverage is measured identically. Only the archive methods, the orange arrow, read it while searching.

**Slide 8: Search only avoidable scenarios** (3:53–4:35, 100 words)

Our first formal ingredient removes unavoidable scenarios. We derived the minimum safe gap: the shortest initial gap from which any controller can meet all three requirements, that is, the braking distance plus the margin for the 2-metre and 1-second limits. Proposition 1 says this bound is exact. The key step is that full braking is pointwise optimal, since any other control leaves the car faster. We search the gap only from that minimum up to 80 metres, which always works because the minimum is at most 73.4 metres. So every failure we find is the controller’s fault, never impossible physics.

**Slide 9: Ranking crashes and defining “different”** (4:35–5:05, 74 words)

The second ingredient makes failures comparable. A collision scores minus 10 minus its impact speed, and everything else keeps its robustness, which is at least minus 2. So every collision ranks below every near miss, and faster crashes rank lower. To define “different”, a category combines the outcome and its severity, whether friction is low, and whether the sensor is degraded: 11 times 2 times 2, or 44 categories, fixed before the final experiments.

**Slide 10: A provably dominant novelty bonus** (5:05–5:46, 99 words)

Third, the archive-guided Covariance Matrix Adaptation Evolution Strategy subtracts a bonus of 30 from any sample that reaches an unseen category. Proposition 2 says this bonus always wins: failures score between minus 30 and 0, so a new-category sample lands below minus 30, and every other sample stays at or above it. This optimizer uses only ranks, so it moves toward any new category it finds, and otherwise follows severity. With the bonus at zero it reproduces the baseline exactly, so comparisons isolate the archive. Our second method, archive mutation, simply perturbs the stored failure of a random category.

## Results

**Slide 11: Archive mutation covers the most failures** (5:46–6:21, 83 words)

Now the results: 30 seeds, three budgets, 168,000 simulations. Archive mutation, labelled “diversity-aware”, leads at every budget. At 1,000 simulations it reaches 33.2 of 44 categories, against 29.1 for random search and 23.3 for the Covariance Matrix Adaptation Evolution Strategy, and the differences hold after Holm correction. The evolution strategy finds the worst crash, at 47.6 kilometres per hour, but archive mutation is only 1 kilometre per hour behind. Finding a failure is easy here. Finding different failures is what separates the methods.

**Slide 12: Same optimizer, with and without the archive** (6:21–6:54, 80 words)

To isolate the archive, we run the same evolution strategy with and without it, on the same seeds. The archive adds 2.8 to 5.6 categories at every budget, at a severity cost that shrinks to almost nothing. The ablation shows the novelty bonus alone carries the effect, adding 4.2 categories, while seeded restarts add nothing. One surprise: the evolution strategy still trails random search at larger budgets. A third of random scenarios already fail, so uniform sampling is already diverse.

**Slide 13: Low friction dominates, noise rarely matters** (6:54–7:29, 84 words)

Next, why each failure happens. We re-simulate every failure with one condition removed, and the condition whose removal makes it safe is its cause. In our model, low friction alone causes 47% of categories and 81% of collisions, and another 44% are fixed by removing either friction loss or delay. Noise alone caused just 1 of 3,363 failures. No failure is caused by the controller alone, exactly as Proposition 1 guarantees. As we’ll see next, the friction share depends on how we model friction.

**Slide 14: Ten failures, checked three ways** (7:29–8:16, 114 words)

Validation. We took the most severe failure for each pairing of outcome and cause: ten failures covering 97% of the archive, plus three safe near misses. Each replays exactly, becomes safe once its cause is removed, and matches Proposition 3, a closed form for the outcome after emergency braking, to within 2 millimetres. In the clip, a car at 64 kilometres per hour approaches a pedestrian 26 metres ahead, with a sensor 0.45 seconds late. Braking starts when the true gap is 13 metres, but the sensor still reports 19, so the car hits at 20 kilometres per hour. Remove only the delay, on the bottom road, and the car stops 3.5 metres short.

**Slide 15: Replaying the failures in CARLA** (8:16–8:58, 102 words)

Finally, we replayed these cases in the Car Learning to Act driving simulator, on USC’s research cluster. Our controller and sensor stay in the loop, but the car, brakes and tyres become a full vehicle model. In the clip, the same car again brakes too late, but these tyres brake harder than our model, so it stops just under 2 metres short: still a failure, but no crash. Every delay-driven failure still violates a requirement. But three of four friction-driven failures become safe, because our model weakens every brake command on a slippery road, while real tyres only cap the hardest braking.

**Slide 16: What is proved, and what is only measured** (8:58–9:29, 74 words)

To be precise about what formal reasoning established: three propositions about the model, plus soundness. Every failure we report is a real, replayable violation, and it is the controller’s fault. We do not claim completeness: an empty category might still be reachable, so coverage is a lower bound. The method comparisons are empirical, hence the confidence intervals and corrected tests. And the driving-simulator replay checked vehicle dynamics only, not perception or a real car.

## Conclusion

**Slide 17: Different failures, explained, are what a tester needs** (9:29–10:06, 90 words)

To conclude: our hardest challenge was making “more failures” a meaningful goal. That needed avoidable scenarios, a severity-aware score, and categories tied to operating conditions. We contribute three propositions, the archive-guided Covariance Matrix Adaptation Evolution Strategy, a 168,000-simulation evaluation, and failures validated by hand and in a driving simulator. Next: a saturating friction model, simulated radar for perception, and a latency-compensated controller. Our takeaway: one failure took about three simulations. Finding 33 different ones, and knowing why each happens, is what tells you how to fix the controller. Thank you.

## The scenarios in the clips

Reference for the speakers. It is not part of the spoken 10 minutes. Use it to answer questions, or to say one more sentence over a clip if a slide runs short.

Both clips show the same failure, **F2**, a collision caused only by sensor delay. It is the most severe delay-driven collision in the archive.

**The scenario (F2)**

| Parameter | Value | What it means |
|---|---:|---|
| Car speed | 64 km/h (17.6 m/s) | A normal urban-arterial speed |
| Initial gap | 25.9 m | Above the minimum safe gap, so a correct controller could avoid the failure |
| Pedestrian speed | 2.0 m/s, walking ahead in the lane, away from the car | The car closes in at about 15.6 m/s |
| Road friction | 0.75 | A slightly wet road. In our model, the strongest braking is 6 m/s² instead of 8 |
| Sensor delay | 0.45 s | The controller sees where the pedestrian was almost half a second ago |
| Sensor noise | 0.28 m | Small; removing it alone does not prevent the crash |

**Slide 14 clip: our simulator, as found against delay removed**

- **Top road (as found):** because of the delay, the sensed gap is too large. Emergency braking starts at 0.90 s, when the true gap is 13.1 m but the sensor still reports 18.9 m. Braking at 6 m/s² cannot stop the car in 13 m, and it hits the pedestrian at **19.8 km/h**.
- **Bottom road (delay removed):** everything else is identical. Emergency braking starts at 0.25 s, 0.65 s earlier, with 22.1 m left, and the car stops **3.5 m short**.
- **Gap plot:** the two gap curves separate at the moment braking starts. That half-second is the whole difference between a crash and a safe stop.
- **Point to make:** friction and noise are the same in both runs. Removing only the delay fixes the failure, so delay is the cause. The fix is a latency-compensated controller, not better brakes.

**Slide 15 clip: the same F2 scenario in CARLA (chase camera)**

- The controller, sensor delay, noise and random seed are the same as in our simulator. CARLA replaces the car, brakes and tyres with a full vehicle model, with friction calibrated so the strongest braking is μ·g = 7.4 m/s².
- **What happens:** the car again brakes late because of the delay. Because CARLA's tyres allow 7.3 m/s² of emergency braking instead of our 6.0, it stops **2.0 m behind** the pedestrian instead of hitting them. The closest gap of 1.96 m is just under the 2 m limit, and the time to collision drops to 0.73 s, under the 1 s limit, so it is still a failure: a near miss rather than a crash.
- **With the delay removed in CARLA** (not shown on the slide), the car stops 6.5 m short and is safe. So the cause is the same in both simulators; only the severity changes.
- **Things viewers may notice:** the car stays centred in its lane (lane keeping is on), and the pedestrian walks at exactly its saved 2.0 m/s from the first frame.

**Other CARLA clips (in [experiment_results/carla_replay/](../../experiment_results/carla_replay/), not on the slides)**

- **F1, low friction (μ = 0.35), 72 km/h, 59.7 m gap:** a 48.2 km/h crash in our simulator becomes a 1.4 m near miss in CARLA. Our model weakens every brake command by μ, so the 4 m/s² warning brake gives only 1.4 m/s². In CARLA the tyres only cap braking at the physical limit (μ·g = 3.4 m/s²), so the car brakes at about 3.2 m/s² from the first warning.
- **F5, low friction (μ = 0.52), 66 km/h, 78.3 m gap:** in our simulator the car closes to a 0.00 m gap (an unsafe separation, not a recorded collision) but stops 7.9 m away in CARLA. The warning brake alone is enough when it isn't weakened (4.0 m/s² in CARLA, against 2.1 in our model). This is the clearest example of the friction-modelling gap behind slide 15's "3 of 4 safe".
