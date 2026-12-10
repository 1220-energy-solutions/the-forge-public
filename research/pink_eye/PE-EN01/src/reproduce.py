"""Optional numerical reproduction of one released pair using the portable adapter."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

from acceptance import compare, order, regression_delta
from diagnostics import analyze
from integrators import solve
from physics import DATA, HORIZON, launch, load_field


def json_value(value):
    if isinstance(value, dict):
        return {key: json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [json_value(item) for item in value]
    if isinstance(value, np.generic):
        return json_value(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", choices=tuple(f"{n:03}" for n in range(1, 11)))
    parser.add_argument("output", type=Path, help="New output JSON file")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output file")
    with (DATA/"pilot_manifest.csv").open(newline="") as stream:
        row = next(r for r in csv.DictReader(stream) if r["pair_id"] == args.pair)
    x, v = launch(row)
    result = {}
    archived = None
    if args.pair == "001":
        archived = json.loads((DATA.parent/"evidence/regression_and_fields.json").read_text())
    for config in ("A", "B"):
        field = load_field(config)
        runs = {}
        reference = {}
        for method, steps in [("boris", (250., 125., 62.5)), ("dop", (2000., 1000.))]:
            for step in steps:
                trace = solve(field, x, v, HORIZON, step, method, lambda *_: None,
                              sample_ps=250. if method == "dop" else None)
                summary, *_ = analyze(trace, field)
                key = f"{method}_{step:g}ps"
                runs[key] = (trace.states, summary)
                reference[key] = {"numerical_status": trace.status, "diagnostics": summary}

        def accuracy(first, second):
            a, sa = runs[first]
            b, sb = runs[second]
            test = compare(a, b, sa, sb, HORIZON)
            test["passed"] &= all(reference[k]["numerical_status"]["status"] == "complete"
                                  for k in (first, second))
            return test

        coarse = accuracy("boris_250ps", "boris_125ps")
        fine = accuracy("boris_125ps", "boris_62.5ps")
        result[config] = {"runs": reference, "boris_250_to_125": coarse,
                          "boris_125_to_62_5": fine, "convergence": order(coarse, fine),
                          "dop_caps": accuracy("dop_2000ps", "dop_1000ps"),
                          "boris_to_dop_2000ps": accuracy("boris_62.5ps", "dop_2000ps"),
                          "boris_to_dop_1000ps": accuracy("boris_62.5ps", "dop_1000ps")}
        if archived:
            result[config]["archive_regression"] = regression_delta(runs["boris_62.5ps"][1],
                                                                     archived[config]["reference"])
    with args.output.open("x") as stream:
        json.dump(json_value({"pair": args.pair, "configuration_results": result}), stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
