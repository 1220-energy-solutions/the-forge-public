"""Numerical comparison and regression metrics."""
import math

import numpy as np

from diagnostics import norm, radial

POSITION_LIMIT = 1e-4
EVENT_LIMIT = 1e-8
FRACTION_LIMIT = 1e-3
FIELD_LIMIT = 1e-12


def sequence(a, b, key="time_s", kind=True, time_limit=EVENT_LIMIT, position_limit=POSITION_LIMIT):
    return (len(a) == len(b) and all(
        (not kind or u["kind"] == v["kind"]) and abs(u[key]-v[key]) <= time_limit and
        ("position_m" not in u or norm(np.subtract(u["position_m"], v["position_m"])) <= position_limit)
        for u, v in zip(a, b)))


def compare(a, b, sa, sb, duration):
    available = min(a[-1, 0], b[-1, 0])
    t = np.linspace(0, available, max(2, round(available/250e-12)+1))
    u, v = [np.column_stack([np.interp(t, q[:, 0], col) for col in q[:, 1:10].T]) for q in (a, b)]
    dp, dv = (float(norm(u[:, i:i+3]-v[:, i:i+3]).max()) for i in (0, 3))
    speed = float(norm(a[0, 4:7]))
    radius_budget = max(abs(sa[k]-sb[k]) for k in ("min_radius_m", "max_radius_m", "final_radius_m"))
    r = norm(u[:, :3])
    s = norm(v[:, :3])
    fa = np.einsum("ni,ni->n", np.cross(u[:, 3:6], u[:, 6:]), u[:, :3])/r.clip(1e-15)
    fb = np.einsum("ni,ni->n", np.cross(v[:, 3:6], v[:, 6:]), v[:, :3])/s.clip(1e-15)
    force = float(np.max(np.abs(fa-fb))/max(np.max(np.abs(fa)), np.max(np.abs(fb)), 1e-12))
    ca, cb = sa["gyro_candidates"], sb["gyro_candidates"]
    wa, wb = sa["weak_field_events"], sb["weak_field_events"]
    weak_limit = max(FIELD_LIMIT, .05*max(sa["minimum_field_T"], sb["minimum_field_T"]))
    weak = (sequence(wa, wb, "start_s", False) and
            sequence(wa, wb, "end_s", False) and sequence(wa, wb, "min_time_s", False) and
            all(x["threshold_floor_encounter"] == y["threshold_floor_encounter"] and
                x["recovery_candidate"] == y["recovery_candidate"] for x, y in zip(wa, wb)) and
            abs(sa["minimum_field_T"]-sb["minimum_field_T"]) <= weak_limit)
    nonadiabatic = [s["strong_nonadiabatic_events_outside_weak_field"] for s in (sa, sb)]
    strong_agreement = (sequence(*nonadiabatic, "start_s", False) and
                        sequence(*nonadiabatic, "end_s", False) and all(
                            x["recovery_candidate"] == y["recovery_candidate"]
                            for x, y in zip(*nonadiabatic)))
    gyromotion = (len(ca) == len(cb) and abs(sa["nominal_gyrocycles"]-sb["nominal_gyrocycles"]) <= .02 and
                  abs(sa["resolution_valid_fraction"]-sb["resolution_valid_fraction"]) <= .05 and
                  sequence(ca, cb, "end_s", False) and all(
                      abs(x["period_s"]-y["period_s"]) <= .05*max(x["period_s"], y["period_s"]) and
                      abs(x["amplitude_m"]-y["amplitude_m"]) <= max(POSITION_LIMIT, .05*x["amplitude_m"])
                      for x, y in zip(ca, cb)))
    circulation = True
    for key in ("position_circulation", "guiding_center_circulation"):
        left, right = sa[key]["candidates"], sb[key]["candidates"]
        circulation &= len(left) == len(right) and all(
            abs(x["period_s"]-y["period_s"]) <= .15*x["period_s"] and
            abs(np.dot(x["axis"], y["axis"])) >= .95 for x, y in zip(left, right))
    circulation &= sa["compound_motion_candidate"] == sb["compound_motion_candidate"]
    clear = all(row["minimum_filament_clearance_m"] > 1e-6 for row in (sa, sb))
    grazing = any(not row["first_outward_crossing"] and abs(row["max_radius_m"]-.5) <= POSITION_LIMIT
                  for row in (sa, sb))
    qa, qb = [[e for e in row["parallel_reversals"] if e["classification"] == "adiabatic_mirror_candidate"]
              for row in (sa, sb)]
    checks = dict(complete=abs(available-duration) <= 1e-18, position=dp <= POSITION_LIMIT,
                  velocity=dv <= FRACTION_LIMIT*speed, radial_force=force <= FRACTION_LIMIT,
                  radii=radius_budget <= POSITION_LIMIT, turns=sequence(sa["radial_turns"], sb["radial_turns"]),
                  crossings=sequence(sa["boundary_events"], sb["boundary_events"]) and not grazing,
                  residence=abs(sa["residence_inside_s"]-sb["residence_inside_s"]) <=
                  max(1, len(sa["boundary_events"]))*EVENT_LIMIT,
                  gyro=gyromotion, weak=weak, strong_nonadiabatic=strong_agreement,
                  circulation=circulation, clearance=clear,
                  mirrors=sequence(qa, qb))
    return dict(passed=all(checks.values()), checks=checks, max_position_difference_m=dp,
                max_velocity_difference_mps=dv, radial_lorentz_fraction_difference=force,
                radius_error_m=radius_budget, elapsed_observation_s=float(available))


def order(coarse, fine):
    result = {}
    ok = True
    for key, floor in (("max_position_difference_m", 1e-12), ("max_velocity_difference_mps", 1e-7)):
        a, b = coarse[key], fine[key]
        val = math.log2(a/b) if a > 0 and b > 0 else None
        result[key] = val
        ok &= max(a, b) <= floor or (val is not None and 1.5 <= val <= 2.5)
    return dict(passed=ok, observed= result)


def regression_delta(summary, reference):
    metrics = {k: abs(summary[k]-reference[k]) for k in ("min_radius_m", "max_radius_m", "final_radius_m")}
    turns = sequence(summary["radial_turns"], reference["radial_turns"])
    crossing = bool(summary["first_outward_crossing"]) == bool(reference["first_outward_crossing"])
    errors = [abs(a["time_s"]-b["time_s"]) for a, b in zip(summary["radial_turns"], reference["radial_turns"])]
    return dict(passed=bool(max(metrics.values()) <= POSITION_LIMIT and turns and crossing),
                radius_absolute_errors_m=metrics, turning_time_absolute_errors_s=errors,
                turn_sequence_and_positions_agree=turns, crossing_agrees=crossing)
