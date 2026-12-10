# Operation Pink Eye · PE-EN01

Gardeners of the Galaxy · The Forge Research Council  
Project Director Frank Cooper · December 10, 2026

PE-EN01 is a computational study of how low-energy proton trajectories respond to two prescribed magnetic fields in an idealized spherical array of 32 coil assemblies. The reviewed public release covers ten launch conditions, each used in both fields. The objectives were to compare radial motion, diagnostic crossings, finite-time residence, weak-field passages and locally resolvable gyromotion, and to look for evidence of mirroring or repeated circulation.

## Configurations and method

Both configurations use the [same 320 ideal circular filaments](data/loops.csv), arranged as 32 ordered assemblies of ten turns. A is the baseline. Every assembly carries 750 A per turn, column `L000_A_per_turn`. B is the PE-RT05 upstream-matched redistribution `C_upstream`. Its complete ordered current vector is column `L100_A_per_turn`. Both static fields use the same coil axes and signed current convention. The release includes the full-precision [current vectors](data/current_vectors.csv) and [assembly geometry](data/assemblies.csv).

Each pair starts at the same recorded Cartesian position and velocity in A and B. [Exact pilot initial conditions](data/pilot_manifest.csv) include the 5, 10 and 20 eV launch energies, pitch angles and selection roles. The test particle is a proton with mass 1.67262192369 × 10⁻²⁷ kg and charge 1.602176634 × 10⁻¹⁹ C. The model advances the classical nonrelativistic Lorentz equation in the static field over 20 µs. The 0.5 m sphere defines diagnostic crossing and residence. [Experiment design](reports/EXPERIMENT_DESIGN.md)

## Results and limitations

**Twenty primary trajectories completed and passed numerical acceptance.** The 100 integrations comprised 60 Boris solves at 250, 125 and 62.5 ps and 40 independent DOP853 solves with maximum steps of 2 and 1 ns. Fresh Pair 001 runs reproduced the archived regression. Across the pilot, the largest tested Boris–DOP853 discrepancies were 4.79 × 10⁻⁹ m in position and 8.47 × 10⁻⁴ m/s in velocity. The largest relative kinetic-energy drift was 8.99 × 10⁻¹⁴. The numerical checks assess agreement within this prescribed-field model. Physical validation would require independent experimental measurements. [Acceptance criteria](reports/ACCEPTANCE_CRITERIA.md) · [Pilot Council results](reports/PILOT_COUNCIL_RESULTS.md)

The [boundary dataset](data/boundary_outcomes.csv) records **all 15 outward crossings and the five trajectories right-censored at 20 µs**, including first crossing time and position when observed. No reentry was observed within the window. B spent more time inside the sphere in five pairs, less in four and equal time in one. In Pair 001, B reached a minimum radius 47.08 mm smaller than A with equal residence. The mixed outcomes do not establish a general improvement. [All ten paired results](data/paired_summary.csv) · [Manual crossing review](evidence/manual_crossing_review.json)

Two A trajectories passed below the operational field-frame threshold. The sampled minima were 2.19 × 10⁻¹⁰ T for 003-A and 1.23 × 10⁻¹³ T for 010-A. The solver comparisons support near-zero-field passages. Exact null intersection and gyromotion through those intervals remain unresolved. The field survey supplies candidates within its sampled domain. The ten launches and finite observation window constrain any generalization. **Plasma confinement, adiabatic mirroring and repeated circulation were not demonstrated by this pilot.** Gyromotion recovery also remains unestablished. [Field survey](data/weak_field_survey.json)

The single-worker run took 12,529.04 s, about 3 h 29 min, with 418 MiB peak RSS. The pilot directory used about 1.57 GiB, above the preflight projection and within the experiment's 5 GiB cap. [Preflight report](reports/PREFLIGHT_REPORT.md)

## Release contents

- [Council readiness review](reports/COUNCIL_REVIEW.md), [Council pilot results](reports/PILOT_COUNCIL_RESULTS.md) and [preflight](reports/PREFLIGHT_REPORT.md).
- [Per-integration summaries for all 100 solves](data/integration_summaries.jsonl), [solver comparisons](evidence/pairs.json) and [pilot result record](evidence/results.json).
- Matched-scale figures for [001](figures/001_trajectory.png), [003](figures/003_trajectory.png), [006](figures/006_trajectory.png) and [010](figures/010_trajectory.png), plus archive and short-validation figures listed in the manifest.
- [Reproduction and evidence audit](REPRODUCTION.md), [software and input provenance](data/provenance.json), [SHA-256 checksums](SHA256SUMS), [complete publication manifest](PUBLICATION_MANIFEST.tsv) and [raw dataset inventory](data/raw_dataset_inventory.csv).
- [Release scope, licensing review and withheld materials](RELEASE_SCOPE.md).

Follow the physics. Share the knowledge.
