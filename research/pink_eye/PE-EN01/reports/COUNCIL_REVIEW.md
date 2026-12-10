# The Forge Research Council · PE-EN01 readiness review

**PE-EN01 PILOT PRODUCTION ON HOLD — AWAITING PROJECT DIRECTOR APPROVAL.**

Implementation and bounded validation are complete. No pilot production or remaining-ensemble production was launched. After an initial bounded 30-attempt run, a second bounded 30-attempt run validated the final reporting of strong nonadiabatic intervals. Both runs and their attempt files remain available.

## Frozen design and source verification

| Frozen artifact | SHA-256 |
| --- | --- |
| [100 initial conditions](../data/provenance.json) | `e1c6f5ad584daf56abf549535ff2fcf8951b9941a9274cbde71c3e8ea205563e` |
| [Ten-pair pilot](../data/pilot_manifest.csv) | `f2db70dba041a876937e6c6dd318dbaaa0eb45ef511d78cbf9f906c17304dcb5` |
| [A/B current-vector export](../data/current_vectors.csv) | `2b33c09973f5b56ef1e902867bb47398e4d1377e736677b1a103c5795bde98f9` |
| [Provenance](../data/provenance.json) | `40888313c56a81d8442c0d6fd4fc43f0461c8ea08c44772f32aa55b9cce1d9a4` |
| [Weak-field survey](../data/weak_field_survey.json) | `3884024d78a5b378a96ba93b520ed7a131e3a40ef970fc4622ebf193320272ec` |

Both Director-supplied fingerprints matched. The magnetic source SHA-256 is `64bc795ae103474a697c4d11f2f4a7ec2fe56069c108e4bd50f116f29b154e7a`. The original seven-column PE-RT05 current table SHA-256 is `2c3d3d13436a930c46eda7cb9e780821e1b5e8b6eb9688c59e3fee4bd669d50c`. Both 32-assembly vectors retain source order and full precision. The field checks passed at 141 locations per configuration, including all 100 launch positions. Worst disagreement across the scalar, batch and independent circle sums was 4.20 × 10⁻¹⁷ T. Native archived field vectors matched at the sampled nodes.

The manifest contains 30/40/30 launches at 5/10/20 eV, 33/34/33 launches across the three radial bands, 36 pentagonal, 32 hexagonal and 32 inter-face positions across 12 angular regions, ten launches in each 18° pitch interval, and 25/25/24/24 valid gyrophases across four sectors. Pair 002 is parallel and 003 is antiparallel in A. Pair 010 is directed toward the center in both members. Launch clearances exceed 28.0 mm throughout. Across all launches the A/B field-vector difference ranges from 1.63 × 10⁻¹⁸ T at the original launch to 2.57 mT. The five frozen random reference pairs are 016, 035, 085, 097 and 098. The sampled angular neighborhoods and full Cartesian vectors are documented in the frozen sources. [Sampling and diagnostic design](EXPERIMENT_DESIGN.md)

## Numerical results

Read-only replay of both 320,001-row native archive histories reproduced the full-precision extrema, final radii, radial turning times and diagnostic boundary classifications. Values below are shown for convenient review. Acceptance used the original precision.

| Configuration | Minimum radius (mm) | Maximum radius (mm) | First outer turn (µs) | First inner turn (µs) | Boundary observation |
| --- | ---: | ---: | ---: | ---: | --- |
| A | 217.236109989 | 356.987842873 | 6.725370741507 | 13.669723743497 | Right-censored at 20 µs |
| B | 170.156009800 | 354.759617539 | 6.665630983734 | 14.422195895589 | Right-censored at 20 µs |

For the archived launch, B−A was −47.0801 mm in minimum radius and −2.2282 mm in maximum radius, with 20 µs of measured inside residence in both. The first outer turn occurred earlier in B and the first inner turn occurred later. These are paired finite-time observations. Fresh 20 µs integrations of both members are pending pilot approval. [Native replay and field verification](../evidence/short_regression_and_fields.json) · [Matched-scale archive plot](../figures/001_archived_regression.png)

The final new integrations covered A and B for 001, 004 and 010 at 250, 125 and 62.5 ps Boris and 2 and 1 ns DOP853 caps. All 30 attempts completed 120 ns and all three pairs passed. Boris observed orders across position and velocity were 1.9977–2.0072. The maximum difference between 62.5 ps Boris and 1 ns DOP853 was 2.23 × 10⁻¹² m in position and 3.23 × 10⁻⁶ m/s in velocity. The largest relative kinetic-energy drift across attempts was 5.33 × 10⁻¹⁵. The smallest measured clearance bound was 31.49 mm.

**250 ps is the provisional screening choice** because it was the fastest tested step and passed the short comparisons. The proposed pilot runs the complete 250→125→62.5 ps convergence sequence for every member, with predetermined and triggered DOP853 checks. The production selector retains the finest completed candidate for reported diagnostics and labels a disagreement unresolved. Representative 20 µs results are needed before adopting a coarser default for later work. [Acceptance specification](ACCEPTANCE_CRITERIA.md) · [Final pair comparisons](../evidence/short_results.json)

Over 120 ns the six trajectories traversed at most 0.0224 nominal gyrocycles. There were no radial turns, boundary crossings, weak-field encounters or resolved gyrocycles in these short windows. The strong-nonadiabaticity heuristic flagged intervals in both members of 001 and 010 without a resolved change in gyromotion. The synthetic tests exercised the uniform-field helix and amplitude, transported phase across coordinate poles, singular filament rejection, energy and step guards, weak and undefined field frames, a parallel mirror candidate, outward crossing and reentry, and the distinction between repeated circulation and a single arc. All nine tests passed. [Diagnostic test log](../evidence/diagnostic_test_log.txt) · [Outer-region short plot](../figures/004_short_validation.png) · [Weak-field-directed short plot](../figures/010_short_validation.png)

## Preliminary field survey

The independent survey evaluated 7,129 eligible positions per configuration from 7,153 Cartesian grid points in a 0.48 m sphere, with 16 targeted refinements per field. A's grid minimum was approximately 4.84 × 10⁻¹⁹ T. At the origin, the scalar residual was about 3.88 × 10⁻¹⁹ T and the largest numerical Jacobian singular value was about 2.02 × 10⁻¹³ T/m, consistent with a degenerate low-field center candidate. B's grid minimum was 79.74 µT. Refinement yielded ten distinct isolated root candidates within the reporting sphere. The largest directly checked residual among these ten was about 1.70 × 10⁻¹⁴ T. Full coordinates and singular values are recorded per candidate. The survey is partial, excludes the exterior and filament neighborhoods, and provides no topological coverage guarantee. Its solver emitted a warning that the chosen gradient tolerance was below machine epsilon, so residual and Jacobian values support the stated candidate classifications. [Survey evidence](../data/weak_field_survey.json)

## Resources and review decision

The final short run took 34.67 s with 171.0 MiB peak RSS and 2.87 MB in compressed trajectory output. The synthetic full-grid analysis peaked at 668.4 MiB and wrote a 32.7 MB native trajectory. Recommend one worker. The ten-pair pilot is estimated at 3.8–4.5 hours and the complete 100-pair program at 31–45 hours for the initial solver levels. Event-heavy refinement can increase runtime and trigger the 5 GiB stop. Compact-output scenarios, assumptions and per-solver measurements are in the preflight report. [Preflight and resource report](PREFLIGHT_REPORT.md) · [Exact created-file inventory](../PUBLICATION_MANIFEST.tsv)

The entire prepared experiment occupies about 38 MiB on disk, including both short suites, plots and the analytical benchmark.

The short horizon leaves full-horizon step suitability, event recovery, mirror classification, circulation, sustained residence and stronger gradients pending. The diagnostic sphere is a finite-time measurement convention. The experiment's conclusions concern classical individual trajectories, with plasma confinement, fusion feasibility and hardware performance outside its scope.
