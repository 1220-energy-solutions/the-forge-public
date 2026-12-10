"""Archived drift–rotate–drift Boris push and independent Lorentz DOP853."""
from dataclasses import dataclass
import math

import numpy as np
from scipy.integrate import DOP853

from physics import QM, SINGULAR

ENERGY_LIMIT = 1e-10
STEPS_PS = (250., 125., 62.5, 31.25)
MAX_STEPS = 640_000
# t, x/y/z, vx/vy/vz, Bx/By/Bz, filament distance, drift/dense clearance bound
WIDTH = 12


@dataclass
class Trace:
    states: np.ndarray
    midpoints: np.ndarray
    status: dict


class Rejection(Exception):
    pass


def guard(field, before, mid, after, d0, dm, d1, h, speed, drift):
    bound = min(d0, dm, d1) - speed*h/4
    peak = max(np.linalg.norm(before), np.linalg.norm(mid), np.linalg.norm(after))
    change = max(np.linalg.norm(a-b) for a, b in ((before, mid), (mid, after), (before, after)))
    metrics = dict(omega_dt=QM*peak*h, relative_field_change=change/max(peak, field.floor),
                   filament_step_ratio=speed*h/max(bound, SINGULAR),
                   energy_drift=drift, clearance_bound_m=bound)
    accepted = bool(np.isfinite(list(metrics.values())).all() and drift <= ENERGY_LIMIT and
                    bound > SINGULAR and metrics["omega_dt"] <= .1 and
                    metrics["relative_field_change"] <= .05 and metrics["filament_step_ratio"] <= .1)
    return accepted, metrics


def solve(field, x, v, duration, step_ps, method, notify, sample_ps=None):
    cap = step_ps * 1e-12
    sample_h = cap if sample_ps is None else sample_ps*1e-12
    n = math.ceil(duration / sample_h - 1e-9)
    if n > MAX_STEPS:
        raise ValueError("Sampling ceiling exceeded")
    times = np.arange(n+1)*sample_h
    times[-1] = duration
    states = np.empty((n+1, WIDTH))
    mids = np.empty((n, 3))
    speed2 = float(v @ v)
    speed = math.sqrt(speed2)
    b, d = field.sample(x)
    states[0] = [0., *x, *v, *b, d, d]
    used, steps = 1, 0
    peak = dict(omega_dt=0., relative_field_change=0., filament_step_ratio=0.,
                energy_drift=0., clearance_bound_m=d)
    failure = None
    fired = None
    status = "complete"
    active_t = 0.

    def accept(h, mb, md, nb, nd, velocity):
        nonlocal fired
        accepted, metrics = guard(field, b, mb, nb, d, md, nd, h,
                                  max(speed, float(np.linalg.norm(velocity))),
                                  abs(float(velocity @ velocity)/speed2-1))
        if not accepted:
            fired = metrics
            raise Rejection("Step exceeded PE-RT05 field, energy or clearance guards")
        for key in metrics:
            combine = min if key == "clearance_bound_m" else max
            peak[key] = combine(peak[key], metrics[key])
        return metrics["clearance_bound_m"]

    try:
        if method == "boris":
            for j in range(1, n+1):
                active_t = float(times[j])
                # Match archive arithmetic for all full steps.
                h = cap if j < n else active_t-float(times[j-1])
                y, w, mb, md = field.push(x, v, h)
                nb, nd = field.sample(y)
                bound = accept(h, mb, md, nb, nd, w)
                states[j] = [active_t, *y, *w, *nb, nd, bound]
                mids[j-1] = x + v*(h/2)
                x, v, b, d = y, w, nb, nd
                used, steps = j+1, j
                if j % 128 == 0:
                    notify(steps, active_t, states[j, :7])
        elif method == "dop":
            def rhs(_, y):
                return np.r_[y[3:], QM*field.baseline.cross(y[3:], field.sample(y[:3])[0])]

            rtol = 1e-12 if step_ps >= 2000 else 1e-13
            solver = DOP853(rhs, 0., np.r_[x, v], duration, max_step=cap, rtol=rtol,
                            atol=np.array([1e-14]*3+[1e-8]*3)*(rtol/1e-12))
            bounds = np.full(n+1, np.inf)
            middle_times = (times[:-1]+times[1:])/2
            mid_used = 0
            while solver.status == "running":
                if steps >= MAX_STEPS:
                    raise Rejection("DOP853 internal-step ceiling exceeded")
                message = solver.step()
                active_t = solver.t
                if solver.status == "failed":
                    raise Rejection(str(message))
                dense = solver.dense_output()
                h = solver.step_size
                middle = dense(solver.t - h/2)
                mb, md = field.sample(middle[:3])
                nb, nd = field.sample(solver.y[:3])
                bound = accept(h, mb, md, nb, nd, solver.y[3:])
                b, d = nb, nd
                end = np.searchsorted(times, solver.t, side="right")
                mid_end = np.searchsorted(middle_times, solver.t, side="right")
                bounds[used:min(end+1, n+1)] = np.minimum(bounds[used:min(end+1, n+1)], bound)
                if end > used:
                    states[used:end, 0] = times[used:end]
                    states[used:end, 1:7] = dense(times[used:end]).T
                    states[used:end, 11] = bounds[used:end]
                    used = end
                if mid_end > mid_used:
                    mids[mid_used:mid_end] = dense(middle_times[mid_used:mid_end])[:3].T
                    mid_used = mid_end
                steps += 1
                if steps % 32 == 0:
                    notify(steps, active_t, np.r_[solver.t, solver.y])
        else:
            raise ValueError(f"Unknown method {method}")
    except (Rejection, field.anchor.ResolutionError) as exc:
        status, failure = "rejected", str(exc)
    except InterruptedError as exc:
        status, failure = "interrupted", str(exc)

    if method == "dop":
        # Complete magnetic histories in batches after preserving the accepted dense grid.
        for start in range(1, used, 1024):
            segment = states[start:min(start+1024, used)]
            segment[:, 7:10], segment[:, 10] = field.direct(segment[:, 1:4])
        if status == "complete" and used != n+1:
            status, failure = "rejected", "Incomplete reference grid"
    actual = float(states[used-1, 0])
    result = dict(status=status, reason=failure, requested_duration_s=duration, end_time_s=actual,
                  attempted_time_s=active_t, native_steps=steps, method=method, step_ps=step_ps,
                  diagnostic_step_ps=sample_h*1e12, guards=peak, rejected_step_metrics=fired)
    if method == "dop" and "solver" in locals():
        result.update(rhs_evaluations=solver.nfev, rtol=solver.rtol,
                      clearance_bound_type="dense_sample_estimate")
    elif method == "boris":
        result["clearance_bound_type"] = "two_drift_lipschitz_bound"
    return Trace(states[:used], mids[:used-1], result)
