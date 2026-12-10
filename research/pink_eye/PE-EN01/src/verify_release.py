"""Audit published PE-EN01 evidence without integrating trajectories."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads((ROOT/path).read_text())


def table(path):
    with (ROOT/path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    checksums = {}
    for line in (ROOT/"SHA256SUMS").read_text().splitlines():
        sha, filename = line.split("  ", 1)
        path = (ROOT/filename).resolve()
        verify(path.is_relative_to(ROOT) and filename not in checksums, f"Bad path {filename}")
        verify(digest(path) == sha, f"Hash mismatch {filename}")
        checksums[filename] = sha
    provenance = read("data/provenance.json")
    for name in ("pilot_manifest.csv", "current_vectors.csv", "weak_field_survey.json"):
        verify(checksums["data/"+name] == provenance["frozen_sha256"][name], f"Frozen input changed: {name}")
    pilot = table("data/pilot_manifest.csv")
    currents = table("data/current_vectors.csv")
    loops = table("data/loops.csv")
    verify([x["pair_id"] for x in pilot] == [f"{i:03d}" for i in range(1,11)], "Unexpected pilot rows")
    verify([int(x["assembly"]) for x in currents] == list(range(1,33)), "Unexpected assembly order")
    verify(all(float(x["L000_A_per_turn"]) == 750. for x in currents), "Baseline current changed")
    verify([(int(x["assembly_id"]), int(x["turn_id"])) for x in loops] ==
           [(i,j) for i in range(1,33) for j in range(1,11)], "Unexpected loop order")
    results = read("evidence/results.json")
    pairs = read("evidence/pairs.json")
    verify(pairs == results["pairs"] and results["completed_pairs"] == results["validated_pairs"] == len(pilot),
           "Inconsistent pilot results")
    cross = table("data/boundary_outcomes.csv")
    verify(sum(bool(row["first_outward_s"]) for row in cross) == 15 and
           sum(row["diagnostic_outcome"] == "right_censored" for row in cross) == 5,
           "Boundary counts changed")
    for row in cross:
        o = pairs[row["pair_id"]]["observables"][row["configuration"]]
        event = o["first_outward_crossing"]
        verify(row["diagnostic_outcome"] == o["boundary_status"] and
               (float(row["first_outward_s"]) if row["first_outward_s"] else None) ==
               (event["time_s"] if event else None), "Boundary table disagrees with pair evidence")
    counts = Counter((x["method"], x["status"]) for x in results["attempts"])
    verify(counts == {("boris","complete"):60, ("dop","complete"):40}, "Unexpected integration status")
    with (ROOT/"data/integration_summaries.jsonl").open() as stream:
        summaries = [json.loads(line) for line in stream]
    verify(len(summaries) == 100 and {a["trajectory_id"] for a in results["attempts"]} ==
           {a["trajectory_id"] for a in summaries}, "Incomplete integration summaries")
    review = read("evidence/manual_crossing_review.json")
    verify(review["reviewed_pairs"] == 10 and review["flagged_pairs"] == 9 and
           not review["requires_more_integrations"] and
           all(p["both_independent_references_passed"] for p in review["pairs"] if p["material_difference"]),
           "Crossing review incomplete")
    raw = table("data/raw_dataset_inventory.csv")
    verify(sum(x["record_set"] == "pilot" for x in raw) == 100, "Raw pilot inventory incomplete")
    print(f"Verified {len(checksums)} checksums, 10 pairs, 20 primary outcomes, 100 integration summaries, "
          "15 outward crossings, 5 right-censored trajectories and the manual review.")


if __name__ == "__main__":
    main()
