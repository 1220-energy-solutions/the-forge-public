# PE-EN01 preflight and resource report

The host exposed four logical CPUs, 7.6 GiB total memory, about 6.1 GiB available memory, no swap and 31 GiB free disk space. PE-EN01 ran in the existing Forge virtual environment with Python 3.14.4, NumPy 2.5.5, SciPy 1.18.1, Magpylib 6.3.0 and Matplotlib 3.11.2. The runner restricts itself to one CPU, one math-library thread and a 1 GiB address-space ceiling. The previous observations and source files were accessed read-only.

## Measurements

| Measurement | Result |
| --- | ---: |
| Final short-validation elapsed | 34.67 s |
| Final short-validation process CPU | 34.11 s |
| Final short-validation peak RSS | 171.0 MiB |
| Final short-validation compressed trajectory files | 2,872,374 bytes across 30 attempts |
| Analytical full-grid memory benchmark peak RSS | 668.4 MiB |
| Analytical full-grid memory benchmark elapsed | 4.74 s |
| Analytical full-grid compressed trajectory | 32,679,582 bytes |
| Analytical benchmark grid | 640,001 native states, with four resident mock grids totaling 1,200,004 additional rows |
| Analytical benchmark retained event rows | 630,990 |

The benchmark uses a full 20 µs analytical uniform-field trace and no PE-EN01 trajectory integration. Its data exercise analysis, compression, and nearly continuous event retention under the configured process limit. The earlier analysis implementation used in the benchmark lacked strong-event windows outside weak-field regions. The uniform field introduces neither type of window, and the benchmark retained 98.6% of native samples through synthetic resolved-cycle windows.

The final suite's CPU-to-wall ratio was 0.984. Recommend **one worker** for the approved pilot and validation rounds. A single worker fits the measured resident and address-space budgets. Concurrent I/O, additional workloads and representative 20 µs cases inside the actual fields remain unmeasured.

## Projections

Mean observed times per 120 ns attempt and corresponding linear scaling to 20 µs:

| Solver | Short mean wall | Estimated 20 µs wall |
| --- | ---: | ---: |
| Boris 250 ps | 0.579 s | 97 s |
| Boris 125 ps | 0.924 s | 154 s |
| Boris 62.5 ps | 1.605 s | 268 s |
| DOP853 cap 2 ns | 0.613 s | 102 s |
| DOP853 cap 1 ns | 1.095 s | 183 s |

The pilot plan runs the initial Boris triplet for all 20 members and both initial DOP853 caps for both members of six predetermined pairs. At one worker this projects to **3.8 hours**. If all 20 members need both DOP853 caps the estimate rises to **4.5 hours**. The complete 100-pair program, including the pilot, projects to **31 hours** for the initial triplets and eleven predetermined DOP853 pairs, or **45 hours** if every member needs both reference caps. The remaining 90 pairs project to about **27–40 hours** on the same assumptions. These estimates scale model time linearly from short runs. They exclude additional refinements, extended near-filament work, rejected-run reprocessing, and other host load.

For compact histories the nominal 20 µs grid is about 1,001 retained base rows, with about 5,001 regular gradient probes plus event-driven probes. A 40 ns event window adds roughly 160 native rows at 250 ps, 640 at 62.5 ps, or 1,280 at 31.25 ps. State and derived event arrays together use about 160 raw bytes per retained row, plus any gradient probes and compression overhead. As a planning scenario, at 0.5–2 MiB per ordinary compressed attempt plus under 0.3 GiB for selected native histories, the initial pilot would occupy roughly **0.05–0.5 GiB** and the complete 100-pair program roughly **0.4–2.3 GiB**. These are storage scenarios. Event-rich traces can use much more. At the measured analytical event-rich rate of 31.17 MiB per attempt, roughly 150 such outputs would consume nearly the usable allocation by themselves. Trajectory output, rejected attempts, validation, plots, checkpoints, and benchmark evidence share the same 5 GiB allocation.

The runner checks filesystem headroom and allocated experiment bytes during integration and batched field reduction, before each attempt and before output. It reserves 128 MiB for shutdown and up to 112 MiB for an attempt write. One experiment lock prevents concurrent scientific runners. A run stops at storage, attempt, step or elapsed ceiling. Pilot and remaining-ensemble attempt ceilings are 140 and 1,400 respectively, so their most refinement-heavy paths can exhaust the authorization before all planned comparisons. Progress stays readable at the last atomic checkpoint. Additional scientific resolution or storage needs will require review.

Execution records include exact argv, frozen hashes, code hashes, platform limits, wall and CPU time, progress, and trajectory summaries. [Final run manifest](../evidence/short_run_provenance.json) · [Final run results](../evidence/short_results.json) · [Analytical resource benchmark](../evidence/analytical_benchmark.json)
