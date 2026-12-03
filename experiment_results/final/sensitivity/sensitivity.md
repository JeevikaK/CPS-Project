# Sensitivity of the archive gain

Mean paired difference in distinct failure categories [95% bootstrap CI].
"Holds" = the CI is above zero. One setting changed at a time.

| Setting | Value | Diversity-aware − random | Archive-guided CMA-ES − CMA-ES |
|---|---:|---|---|
| TTC safety limit (s) | 0.5 | +1.5 [+0.5, +2.4] holds | +0.9 [+0.0, +1.9] |
| TTC safety limit (s) | 0.75 | +1.5 [+0.5, +2.4] holds | +1.1 [+0.2, +2.1] holds |
| TTC safety limit (s) | 1 (default) | +2.7 [+1.4, +4.0] holds | +1.5 [+0.3, +2.6] holds |
| TTC safety limit (s) | 1.25 | +3.1 [+1.9, +4.3] holds | +4.7 [+3.0, +6.5] holds |
| TTC safety limit (s) | 1.5 | +2.1 [+0.7, +3.4] holds | +4.6 [+2.9, +6.4] holds |
| Brake resume distance (m) | 5 | +2.7 [+1.4, +4.0] holds | +1.6 [+0.6, +2.7] holds |
| Brake resume distance (m) | 7.5 | +2.7 [+1.3, +4.0] holds | +1.7 [+0.6, +2.7] holds |
| Brake resume distance (m) | 10 (default) | +2.7 [+1.4, +4.0] holds | +1.5 [+0.3, +2.6] holds |
| Brake resume distance (m) | 15 | +2.7 [+1.4, +4.0] holds | +1.8 [+0.6, +2.9] holds |
| Brake resume distance (m) | 20 | +2.7 [+1.3, +4.0] holds | +1.7 [+0.6, +2.8] holds |
| Time step (s) | 0.01 | +3.0 [+1.8, +4.0] holds | +2.1 [+0.7, +3.6] holds |
| Time step (s) | 0.025 | +2.7 [+1.5, +3.9] holds | +2.3 [+1.1, +3.6] holds |
| Time step (s) | 0.05 (default) | +2.7 [+1.4, +4.0] holds | +1.5 [+0.3, +2.6] holds |
| Time step (s) | 0.1 | +1.3 [+0.1, +2.5] holds | +2.9 [+1.4, +4.4] holds |

The gain holds in 27 of 28 setting/comparison pairs.
