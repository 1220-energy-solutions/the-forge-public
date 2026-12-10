# Forge Space Systems

The Forge Research Council studies technologies for modular spacecraft. Operation Polaris investigates electromagnetic attitude control. Operation Synapse investigates spherical coil arrays for field synthesis, near-field communication and relative-pose estimation.

## Operation Polaris · Attitude control

**Coupled simulation (POL-004B).** Four numerical cases modeled a 500 kg reference spacecraft with a single rotor and a cage of 32 electromagnetic actuators. Each case commanded a 90° maneuver over 600 seconds and allowed 60 seconds for settling. Two cases used all actuators and two disabled the same actuator pair, using two integration step limits for each configuration. The recorded peak rotor speed was 265.49 RPM. Final numerical pointing residuals ranged from approximately 1.85 × 10⁻¹² to 3.24 × 10⁻¹² degrees. These residuals describe tracking in the numerical model. The two-actuator result applies to the specific pair and maneuver tested.

**Proposed dual-rotor design.** A separate analytical study evaluated two hollow steel rotors, each 150 mm in outside diameter. The 13 mm and 16 mm shells have ideal masses of 6.035393 kg and 7.118822 kg, respectively, for a combined ideal rotor mass of 13.154215 kg. That total covers the steel shells. Electromagnetic torque and current limits, suspension, structural integrity, electrical and thermal losses, and physical pointing performance remain open.

## Operation Synapse · Spherical coil arrays

**Geometry and link benchmarks.** The 32-coil truncated-icosahedral architecture exhibits isotropy in the normalized second moment of its coil axes. In a separate analytical single-link benchmark (SYN-003B), the modeled Shannon capacity reached 16.642833 Mbps at a 10 MHz carrier, 1 MHz bandwidth, 1 A peak drive and approximately 50.10 dB modeled SNR. The benchmark estimates capacity under its coupling and noise assumptions. Physical link throughput remains unmeasured.

**Outage simulation (SYN-FS04).** Across four winding architectures and two copper inventories, all 532,224 modeled outage evaluations returned solver status zero and retained rank-three field controllability. This covers 32,256 single-coil and 499,968 double-coil evaluations. Status zero means the model matched the target field vector.

| Architecture | Median power increase, single outage | Median power increase, double outage | Maximum single-outage power ratio | Maximum double-outage power ratio |
| --- | ---: | ---: | ---: | ---: |
| E1 | 1.2824% | 5.1562% | 2,091.46× | 5,741.37× |
| E2 | 1.5040% | 5.3928% | 714.23× | 1,052.60× |
| E3 | 0.4464% | 2.7118% | 7,309.01× | 13,621.06× |
| E4 | 0.0277% | 1.0434% | 1,436.44× | 6,495.04× |

Power is modeled resistive winding loss relative to the healthy minimum for the same target and inventory. The largest ratios exceeded 13,000 times healthy power. Rank-three controllability leaves practical power and thermal margins open. SYN-FS04 produced no qualifying performance advantage under its comparative screening criteria.

**Relative-pose checkpoint (SYN-008G).** All 14 modeled comparison arms missed both preregistered gates. The accuracy gate required 95th-percentile errors within 5 mm and 2° across all four distance shells. The online latency gate was 50 ms at the 95th percentile, and observed software latency ranged from 84.8 to 302.2 ms across the arms. The confirmatory grid remained unscored under the preregistered stop rule.

## Validation and collaboration

The evidence consists of numerical simulations and analytical benchmarks, along with a proposed rotor design. Hardware validation, physical pointing accuracy, measured communications throughput, demonstrated docking and flight readiness remain open.

We welcome independent reproduction of the models and negative results, comparisons with conventional reaction wheels and coil arrays under matched constraints, and proposals for bench tests of torque, pointing jitter, field synthesis, link throughput and pose estimation. Please include assumptions, units, comparison baselines and uncertainty when sharing results.

Gardeners of the Galaxy · The Forge Research Council  
December 10, 2026
