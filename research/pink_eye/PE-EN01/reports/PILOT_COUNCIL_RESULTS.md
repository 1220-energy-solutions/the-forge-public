# PE-EN01 ten-pair pilot · Council results

Approval record **PE-EN01-20261209-01**. Run **pilot_20261210T003555Z_16292480**. All ten pairs passed the established numerical comparisons at 20 µs. The 100 integrations comprised 60 Boris solves and 40 independent DOP853 solves. All completed at the planned initial solver levels. The reported pilot observations use 62.5 ps Boris. No remaining-ensemble run was launched.

Fresh Pair 001 integrations reproduced both archived turning times and extrema to roundoff and both non-crossings. Across the pilot, the largest tested Boris–DOP853 differences were 4.79e-09 m in position and 0.000847 m/s in velocity. The largest relative kinetic-energy drift was 8.99e-14. The smallest clearance bound was 3.903 mm. Frozen and program fingerprints matched the launch record. [Run manifest](../evidence/pilot_run_provenance.json) · [Results](../evidence/results.json) · [Pair evidence](../evidence/pairs.json)

## Boundary review and paired observations

The manual review compared event sequences, crossing times and positions, and cumulative residence for every pair. Nine pairs triggered the review threshold. Both members of all nine already had passing independent comparisons. Pair 002 exceeded only the location threshold in the crossing review. Its independent comparisons were already scheduled. There were 15 outward crossings across the 20 trajectories and no reentries within the observed horizon. The non-crossing observations are right-censored at 20 µs. [Full manual review](../evidence/manual_crossing_review.json)

| Pair | A first outward (µs) | B first outward (µs) | Crossing position separation (mm) | B−A residence (µs) | B−A minimum radius (mm) | B−A maximum radius (mm) | B−A weak exposure (µs) | Gyrocycle candidates A/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 001 | Right-censored | Right-censored | — | 0 | -47.080100 | -2.228225 | -4.479062 | 0/0 |
| 002 | 5.001370 | 5.007567 | 0.921 | +0.006197 | 0 | -0.701135 | -0.019500 | 2/2 |
| 003 | 19.976680 | Right-censored | — | +0.023320 | +47.591904 | -97.219503 | -5.174187 | 0/0 |
| 004 | 8.834464 | 9.026719 | 11.945 | +0.192255 | +3.859625 | -20.873330 | -0.776188 | 0/0 |
| 005 | 8.247407 | 7.923952 | 14.843 | -0.323455 | 0 | +38.807327 | 0 | 1/2 |
| 006 | Right-censored | 16.982061 | — | -3.017939 | +146.581744 | +213.718879 | -9.190000 | 0/0 |
| 007 | 15.223007 | 14.247972 | 79.856 | -0.975034 | +3.942494 | +48.398075 | -3.973188 | 0/0 |
| 008 | 13.221128 | 11.206951 | 98.879 | -2.014177 | 0 | +81.845977 | 0 | 0/0 |
| 009 | 14.941956 | 15.569898 | 217.234 | +0.627942 | -13.426401 | -34.806791 | +1.394125 | 1/0 |
| 010 | 19.190890 | Right-censored | — | +0.809110 | -2.107501 | -130.663353 | -7.034000 | 0/0 |

B spent longer inside in five pairs, less time in four, and equal time in one. In Pair 001, B reached a minimum radius 47.08 mm smaller than A while residence remained equal. In Pair 006, B crossed around 16.982 µs while A stayed inside through 20 µs. Pairs 003 and 010 had the reverse crossing pattern.

The A trajectories in 003 and 010 passed below the operational field-frame floor. The minimum sampled magnitude for 010-A was about 1.23 × 10⁻¹³ T. These are near-zero field encounters under the stated diagnostic criterion. The pilot yielded no recovery, adiabatic mirror, or repeated circulation candidates. Detected gyrocycle candidates occurred in 002, 005 and 009. These finite-time single-particle results describe the ten selected launches.

Matched-scale trajectory and radius plots. [001 regression](../figures/001_trajectory.png) · [003 A-only crossing](../figures/003_trajectory.png) · [006 B-only crossing](../figures/006_trajectory.png) · [010 weak-field-directed launch](../figures/010_trajectory.png)

## Resources and hold

One worker used 3.480 hours of wall time and reached 418.0 MiB peak RSS. The pilot outputs used 1.57 GiB and the experiment used 1.61 GiB at completion. This was within the 5 GiB limit and above the 0.05–0.5 GiB pilot projection. Straight-line extrapolation from this pilot gives roughly 16 GiB for 100 pairs with similar retention. The remaining pairs may produce different event and validation loads. Before any wider authorization, the Council needs a revised measured storage plan that preserves required evidence under the allocation.

**The remaining ninety pairs are on hold pending separate Project Director approval.**
