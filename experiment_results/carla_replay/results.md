# CARLA replay of the validation cases (vehicle dynamics)

CARLA map Town04, vehicle `vehicle.lincoln.mkz_2020`. Our controller and sensor model (delay, noise and seed as saved) run on the ground-truth gap; CARLA supplies the vehicle, tyres and walker. The car is held in a fixed top gear, so coasting is close to our drag-free model. CARLA's default car is brake-limited at about 5 m/s² whatever the friction, so brake torque is scaled by 6 and tyre friction is set to 1.306 × μ, so that the friction-limited deceleration is μ·g:

| Friction μ | Full-brake deceleration in CARLA (m/s²) | Physical limit μ·g | Our model: 8 min(μ, 1) |
|---|---|---|---|
| 1.0 | 9.99 | 9.81 | 8.00 |
| 0.75 | 7.35 | 7.36 | 6.00 |
| 0.5 | 4.73 | 4.91 | 4.00 |
| 0.35 | 3.17 | 3.43 | 2.80 |

| Case | Cause | As found: simulator | As found: CARLA | Same type | Cause removed: simulator | Cause removed: CARLA | Same type |
|---|---|---|---|---|---|---|---|
| F1 | low friction | collision at 48.2 km/h | min gap 1.38 m, min TTC 0.93 s (unsafe separation) | **no** | safe, min gap 6.63 m, min TTC 2.21 s | safe, min gap 7.21 m, min TTC 1.90 s | yes |
| F2 | sensor delay | collision at 19.8 km/h | min gap 1.96 m, min TTC 0.73 s (unsafe separation) | **no** | safe, min gap 3.50 m, min TTC 1.08 s | safe, min gap 6.48 m, min TTC 1.33 s | yes |
| F3 | friction and delay | collision at 18.0 km/h | safe, min gap 6.32 m, min TTC 2.32 s | **no** | safe, min gap 7.96 m, min TTC 2.58 s | safe, min gap 6.52 m, min TTC 2.40 s | yes |
| F4 | other combination | collision at 39.4 km/h | collision at 18.9 km/h | yes | safe, min gap 7.53 m, min TTC 1.45 s | safe, min gap 7.14 m, min TTC 1.39 s | yes |
| F5 | low friction | min gap 0.00 m, min TTC 0.03 s (unsafe separation) | safe, min gap 7.90 m, min TTC 2.52 s | **no** | safe, min gap 8.57 m, min TTC 2.72 s | safe, min gap 7.94 m, min TTC 2.54 s | yes |
| F6 | friction and delay | min gap 0.00 m, min TTC 0.01 s (unsafe separation) | safe, min gap 6.93 m, min TTC 2.48 s | **no** | safe, min gap 8.35 m, min TTC 2.58 s | safe, min gap 7.25 m, min TTC 2.49 s | yes |
| F7 | sensor delay | min gap 0.01 m, min TTC 0.06 s (unsafe separation) | min gap 2.71 m, min TTC 0.84 s (unsafe ttc) | **no** | safe, min gap 3.98 m, min TTC 1.13 s | safe, min gap 6.42 m, min TTC 1.35 s | yes |
| F8 | friction and delay | min gap 2.06 m, min TTC 0.75 s (unsafe ttc) | min gap 4.41 m, min TTC 0.99 s (unsafe ttc) | yes | safe, min gap 4.01 m, min TTC 1.00 s | min gap 3.33 m, min TTC 0.91 s (unsafe ttc) | **no** |
| F9 | sensor delay | min gap 2.02 m, min TTC 0.71 s (unsafe ttc) | min gap 1.20 m, min TTC 0.55 s (unsafe separation) | **no** | safe, min gap 7.28 m, min TTC 1.35 s | safe, min gap 7.14 m, min TTC 1.33 s | yes |
| F10 | sensor noise | min gap 2.35 m, min TTC 0.78 s (unsafe ttc) | min gap 3.54 m, min TTC 0.94 s (unsafe ttc) | yes | safe, min gap 4.23 m, min TTC 1.05 s | safe, min gap 5.23 m, min TTC 1.14 s | yes |
| S1 | – | safe, min gap 4.92 m, min TTC 1.17 s | safe, min gap 6.66 m, min TTC 1.28 s | yes | safe, min gap 7.45 m, min TTC 1.40 s | safe, min gap 7.04 m, min TTC 1.38 s | yes |
| S2 | – | safe, min gap 2.03 m, min TTC 1.18 s | safe, min gap 7.84 m, min TTC 2.75 s | yes | safe, min gap 7.38 m, min TTC 2.94 s | safe, min gap 8.60 m, min TTC 2.86 s | yes |
| S3 | – | safe, min gap 2.52 m, min TTC 1.01 s | safe, min gap 6.40 m, min TTC 2.33 s | yes | safe, min gap 7.40 m, min TTC 2.84 s | safe, min gap 8.45 m, min TTC 2.70 s | yes |

Same outcome type as found: 6 of 13.

Control checks over all 26 CARLA runs: the ego vehicle stayed within 0.01 m of the pedestrian's line (lane keeping). The pedestrian moves at exactly its saved speed (kinematic placement; the gap uses its scheduled position), and the rendered walker was within 0.09 m of that position.

## Braking tracking

Before the replay: 4 m/s² for 1.5 s, then 8 m/s² to rest, from 20 m/s.

| Friction μ | Warning, commanded 4 | Emergency, commanded min(8, μ·g) |
|---|---|---|
| 1.0 | 4.01 | 9.93 (limit 8.00) |
| 0.5 | 3.84 | 4.72 (limit 4.91) |

In the replay runs (mean while moving, first 0.3 s of each mode skipped):

| Run | μ | Warning (commanded 4) | Emergency (commanded 8) |
|---|---|---|---|
| F1 found | 0.35 | 3.17 | 3.20 |
| F1 removed | 1.0 | 3.95 | – |
| F2 found | 0.75 | 3.92 | 7.28 |
| F2 removed | 0.75 | – | 7.31 |
| F3 found | 0.42 | 3.80 | – |
| F3 removed | 1.0 | 3.95 | – |
| F4 found | 0.62 | 3.69 | 6.07 |
| F4 removed | 1.0 | 3.11 | 8.01 |
| F5 found | 0.52 | 3.95 | – |
| F5 removed | 1.0 | 3.95 | – |
| F6 found | 0.5 | 3.95 | – |
| F6 removed | 1.0 | 3.94 | – |
| F7 found | 0.79 | 3.83 | 7.71 |
| F7 removed | 0.79 | – | 7.75 |
| F8 found | 0.91 | 3.52 | 9.05 |
| F8 removed | 1.0 | 3.54 | 8.00 |
| F9 found | 1.0 | 3.69 | 8.00 |
| F9 removed | 1.0 | 2.74 | 8.01 |
| F10 found | 0.95 | – | 8.01 |
| F10 removed | 0.95 | – | 8.03 |
| S1 found | 0.89 | – | 8.84 |
| S1 removed | 1.0 | – | 8.00 |
| S2 found | 0.36 | 3.27 | – |
| S2 removed | 1.0 | 3.98 | – |
| S3 found | 0.62 | 3.94 | – |
| S3 removed | 1.0 | 3.95 | – |
