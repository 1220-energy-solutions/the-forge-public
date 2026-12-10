# Reproduction and evidence audit

The original pilot used Python 3.14.4, NumPy 2.5.5, SciPy 1.18.1, Magpylib 6.3.0 and Matplotlib 3.11.2. The recorded software versions and SHA-256 fingerprints of the original inputs and programs are preserved in [provenance](data/provenance.json) and the [pilot run record](evidence/pilot_run_provenance.json).

## Verify and analyze the released evidence offline

From this directory, run `python3 -B src/verify_release.py`. This uses only the standard library, checks the release checksums and cross-checks the recorded 10 pairs, 20 primary outcomes, 100 integration summaries, 15 outward crossings, five right-censored observations and the independent crossing-review disposition. Inspect [paired results](data/paired_summary.csv), [boundary outcomes](data/boundary_outcomes.csv) and [numerical comparisons](evidence/pairs.json). Per-attempt summary records are in [JSON Lines format](data/integration_summaries.jsonl), one object per integration, with SI units as named in the fields.

## Optional rerun on a reader-controlled system

The package includes the original PE-EN01 Boris/DOP853 integration and diagnostic modules with a portable field adapter and a new one-pair driver. After installing the pinned packages in an isolated Python 3.14 environment, use the example below to run Pair 001 into a new output file. Use IDs 001–010 once each to reproduce the full pilot matrix. The driver uses the three retained Boris step sizes and two DOP853 caps for each configuration. It records solver and acceptance evidence without recreating the historical storage driver or its trajectory archive.

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  .venv/bin/python -B src/reproduce.py 001 pair-001-reproduction.json
```

The packaged geometry is the binary64 round-trip numeric export of the original 320 ideal loops. The portable field adapter and example driver are new release code. Preparation checked their imports, coil/current ordering and launch-field agreement. The released pilot evidence comes from the original runner. A fresh trajectory integration with this portable driver was outside release preparation. Use the numerical tolerances in [Acceptance criteria](reports/ACCEPTANCE_CRITERIA.md) when comparing independent reruns. This archive supplies the original-law calculation and acceptance records for the two historical regression traces. Replaying those exact historical traces requires their separately retained arrays.

The retained raw trajectory archives are inventoried by relative scientific identifier, byte count and hash in [raw dataset inventory](data/raw_dataset_inventory.csv). Those archives are pending an approved bulk archival solution.
