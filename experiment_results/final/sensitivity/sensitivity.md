# Sensitivity of the archive gain

Mean paired difference in distinct failure categories [95% bootstrap CI].
"Holds" = the CI is above zero. One setting changed at a time.

| Setting | Value | Diversity-aware − random | Archive-guided CMA-ES − CMA-ES |
|---|---:|---|---|
| TTC safety limit (s) | 0.5 | +1.5 [+0.5, +2.4] holds | +0.8 [-0.1, +1.8] |
| TTC safety limit (s) | 0.75 | +1.5 [+0.5, +2.4] holds | +1.0 [-0.0, +2.0] |
| TTC safety limit (s) | 1 (default) | +2.7 [+1.4, +4.0] holds | +3.1 [+1.8, +4.5] holds |
| TTC safety limit (s) | 1.25 | +3.1 [+1.9, +4.3] holds | +3.3 [+1.7, +5.0] holds |
| TTC safety limit (s) | 1.5 | +2.1 [+0.7, +3.4] holds | +3.6 [+1.9, +5.4] holds |
| Brake resume distance (m) | 5 | +2.7 [+1.4, +4.0] holds | +3.0 [+1.6, +4.4] holds |
| Brake resume distance (m) | 7.5 | +2.7 [+1.3, +4.0] holds | +3.3 [+1.9, +4.6] holds |
| Brake resume distance (m) | 10 (default) | +2.7 [+1.4, +4.0] holds | +3.1 [+1.8, +4.5] holds |
| Brake resume distance (m) | 15 | +2.7 [+1.4, +4.0] holds | +3.4 [+2.0, +4.6] holds |
| Brake resume distance (m) | 20 | +2.7 [+1.3, +4.0] holds | +3.5 [+2.2, +4.8] holds |
| Time step (s) | 0.01 | +3.0 [+1.8, +4.0] holds | +2.2 [+0.9, +3.5] holds |
| Time step (s) | 0.025 | +2.7 [+1.5, +3.9] holds | +2.2 [+1.0, +3.3] holds |
| Time step (s) | 0.05 (default) | +2.7 [+1.4, +4.0] holds | +3.1 [+1.8, +4.5] holds |
| Time step (s) | 0.1 | +1.3 [+0.1, +2.5] holds | +2.9 [+1.6, +4.3] holds |

The gain holds in 26 of 28 setting/comparison pairs.
