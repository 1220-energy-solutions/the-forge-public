"""Finite-time radial, local motion, weak-field and recurrence diagnostics."""
import numpy as np

from physics import BOUNDARY, CLOSE, MASS, QM

TAU = 2*np.pi
RADIUS_FLOOR = 1e-3
SAMPLES_PER_GYROPERIOD = 32


def norm(v):
    return np.linalg.norm(v, axis=-1)


def dot(a, b):
    return np.einsum("...i,...i->...", a, b)


def divide(a, b, good):
    return np.divide(a, b, out=np.full(np.broadcast_shapes(np.shape(a), np.shape(b)), np.nan), where=good)


def intervals(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)


def reversals(values, t, x, deadband=0.):
    # Bridge exact-zero plateaus. Ignore intervals where the quantity is undefined.
    valid = np.flatnonzero(np.isfinite(values) & (np.abs(values) > deadband))
    a, b = valid[:-1], valid[1:]
    bad_prefix = np.r_[0, np.cumsum(~np.isfinite(values))]
    good = ((np.signbit(values[a]) != np.signbit(values[b])) &
            (bad_prefix[b+1] == bad_prefix[a]))
    a, b = a[good], b[good]
    q = values[a] / (values[a] - values[b])
    return [{"index": int(j), "kind": "positive_to_negative" if values[i] > 0 else "negative_to_positive",
             "time_s": float(t[i] + f*(t[j]-t[i])),
             "bracket_s": [float(t[i]), float(t[j])], "position_m": (x[i]+f*(x[j]-x[i])).tolist()}
            for i, j, f in zip(a, b, q, strict=True)]


def radial(trace):
    t, x, v = trace.states[:, 0], trace.states[:, 1:4], trace.states[:, 4:7]
    radii = norm(x)
    vr = divide(dot(x, v), radii, radii > 0)
    turns = reversals(vr, t, x, deadband=1e-8)
    for event in turns:
        event["kind"] = "outer" if event["kind"] == "positive_to_negative" else "inner"
        event["radius_m"] = float(norm(event["position_m"]))
    minimum, maximum = float(radii.min()), float(radii.max())
    boundary_events = []
    residence = 0.
    # Solve both quadratic roots on each drift or dense-output half-chord, including double crossings.
    for start in range(0, len(t)-1, 8192):
        stop = min(start+8192, len(t)-1)
        time = t[start:stop]
        half = np.diff(t[start:stop+1])/2
        middles = trace.midpoints[start:stop]
        maximum = max(maximum, float(norm(middles).max()))
        for a, end, offset in ((x[start:stop], middles, time),
                               (middles, x[start+1:stop+1], time+half)):
            d = end-a
            dd = dot(d, d)
            ad = dot(a, d)
            vertex = np.divide(-ad, dd, out=np.zeros_like(dd), where=dd > 0).clip(0, 1)
            minimum = min(minimum, float(norm(a+vertex[:, None]*d).min()))
            c = dot(a, a) - BOUNDARY**2
            disc = ad**2-dd*c
            real = (disc > 0) & (dd > 0)
            q0 = divide(-ad-np.sqrt(disc.clip(0)), dd, real)
            q1 = divide(-ad+np.sqrt(disc.clip(0)), dd, real)
            inside = np.where(real, (q1.clip(0, 1)-q0.clip(0, 1)).clip(0), c < 0)
            residence += float(np.sum(half*inside))
            for q, kind in ((q0, "inward"), (q1, "outward")):
                for j in np.flatnonzero((q > 0) & (q <= 1)):
                    boundary_events.append(dict(kind=kind, time_s=float(offset[j]+q[j]*half[j]),
                                                position_m=(a[j]+q[j]*d[j]).tolist()))
    boundary_events.sort(key=lambda e: e["time_s"])
    first_out = next((e for e in boundary_events if e["kind"] == "outward"), None)
    if trace.status["status"] != "complete":
        boundary_status = "incomplete_with_outward_crossing" if first_out else "incomplete_observation"
    else:
        boundary_status = "outward_crossing_observed" if first_out else "right_censored"
    return {"min_radius_m": minimum, "max_radius_m": maximum, "final_radius_m": float(radii[-1]),
            "final_radial_velocity_mps": vr[-1], "radial_turns": turns,
            "boundary_events": boundary_events, "first_outward_crossing": first_out,
            "boundary_status": boundary_status, "residence_inside_s": residence,
            "boundary_path": "Boris drift segments" if trace.status["method"] == "boris"
            else "DOP853 dense-output half-chords"}, radii, vr


def local(trace, field):
    states = trace.states
    t, x, v, bvec = states[:, 0], states[:, 1:4], states[:, 4:7], states[:, 7:10]
    strength = norm(bvec)
    defined = strength > field.floor
    b = divide(bvec, strength[:, None], defined[:, None])
    vp = dot(v, b)
    perpendicular = v - vp[:, None]*b
    vt = norm(perpendicular)
    omega = QM*strength
    period = divide(TAU, omega, defined)
    rho = divide(vt, omega, defined)
    mu = divide(MASS*vt**2/2, strength, defined & (states[:, 10] > CLOSE))
    pitch = np.degrees(np.arctan2(vt, vp))
    h = np.diff(t)
    nominal = np.r_[0., np.cumsum(h*(omega[1:]+omega[:-1])/2)]
    dir_angle = np.r_[np.nan, np.arctan2(norm(np.cross(b[:-1], b[1:])), dot(b[:-1], b[1:]))]
    travel_rate = np.r_[np.nan, divide(dir_angle[1:], np.diff(nominal), np.diff(nominal) > 0)]
    # Gradient samples are independent field evaluations. Interpolate within the observed trajectory only.
    weak_threshold = .1*strength[0] if defined[0] else None
    weak = strength < weak_threshold if weak_threshold is not None else np.zeros(len(t), dtype=bool)
    weak |= ~defined
    stride = max(1, int(4e-9/max(trace.status["diagnostic_step_ps"]*1e-12, 1e-20)))
    probes = np.arange(0, len(t), stride)
    weak_edges = intervals(weak)
    fine = np.flatnonzero(weak)[::max(1, stride//4)]
    severe = np.argsort(strength, kind="stable")[:128]
    probes = np.unique(np.r_[probes, len(t)-1, fine, severe,
                            np.clip(weak_edges.ravel(), 0, len(t)-1)])
    j = field.jacobian(x[probes])
    jac = np.empty((len(t), 3, 3))
    for u in range(3):
        for w in range(3):
            jac[:, u, w] = np.interp(t, t[probes], j[:, u, w])
    dw = np.einsum("nij,ni->nj", jac, b)
    derivative = divide(jac-b[:, :, None]*dw[:, None, :], strength[:, None, None], defined[:, None, None])
    curvature = norm(np.einsum("nij,nj->ni", derivative, b))
    dir_gradient = np.sqrt(np.einsum("nij,nij->n", derivative, derivative))
    abs_gradient = norm(dw)
    # Zero gradient is a legitimate infinite scale, encoded separately from undefined NaN.
    def scale(numerator, gradient):
        with np.errstate(divide="ignore", invalid="ignore"):
            return numerator/gradient

    lb = scale(strength, abs_gradient)
    epsilon = rho/lb
    eps_direction = rho*dir_gradient
    eps_curvature = rho*curvature
    transit = divide(np.abs(vp)*curvature, omega, defined)
    interval_dt = np.maximum(np.r_[0., h], np.r_[h, 0.])
    samples = divide(period, interval_dt, defined & (interval_dt > 0))
    clearance = (states[:, 10] > CLOSE) & (states[:, 11] > CLOSE)
    adiabatic = (defined & clearance & (epsilon <= .1) & (eps_direction <= .1) &
                 (eps_curvature <= .1) & (transit <= .1))
    gyro = (adiabatic & (samples >= SAMPLES_PER_GYROPERIOD) & (vt > 1e-4*norm(v)))
    mu[~adiabatic] = np.nan

    # Shortest-arc rotation transports the previous transverse velocity into the next
    # field plane. Signed angles between transported and actual vectors are then local.
    k = np.cross(b[:-1], b[1:])
    w = perpendicular[:-1]
    c = dot(b[:-1], b[1:])
    kw = np.cross(k, w)
    transported = w + kw + divide(np.cross(k, kw), (1+c)[:, None], (c > -.999)[:, None])
    dphase = np.arctan2(dot(np.cross(transported, perpendicular[1:]), b[1:]),
                       dot(transported, perpendicular[1:]))
    gyro_links = gyro[:-1] & gyro[1:] & (dir_angle[1:] < .25)
    phase = np.full(len(t), np.nan)
    cycles = []
    segments = intervals(gyro_links)
    for a, stop in segments:
        end = stop+1
        phase[a:end] = np.r_[0., np.cumsum(dphase[a:stop])]
        unwrapped = -phase[a:end]
        rising = np.maximum.accumulate(unwrapped)
        ids = np.searchsorted(rising, np.arange(1, int(rising[-1]/TAU)+1)*TAU)
        left = a
        for id_ in ids+a:
            q = slice(left, id_+1)
            measured = (phase[left]-phase[id_])/TAU
            expected = (nominal[id_]-nominal[left])/TAU
            if (id_-left >= 32 and .8 <= expected <= 1.2 and .9 <= measured <= 1.1 and
                    np.mean(dphase[left:id_] < 0) >= .9):
                centers = x[q]+np.cross(v[q], b[q])/omega[q, None]
                drift = np.linspace(centers[0], centers[-1], id_-left+1)
                offset = x[q]-drift
                amplitude = norm(offset - dot(offset, b[q])[:, None]*b[q])
                cycles.append(dict(start_s=float(t[left]), end_s=float(t[id_]), period_s=float(t[id_]-t[left]),
                                   nominal_cycles=float(expected), observed_cycles=float(measured),
                                   amplitude_m=float(np.median(amplitude)),
                                   median_local_rho_m=float(np.median(rho[q]))))
            left = id_

    center = x + divide(np.cross(v, b), omega[:, None], gyro[:, None])
    props = dict(B_T=strength, parallel_mps=vp, perpendicular_mps=vt, pitch_deg=pitch,
                 omega_rad_s=omega, frequency_Hz=omega/TAU, nominal_period_s=period,
                 formal_rho_m=rho, valid_mu_J_per_T=mu, LB_m=lb,
                 direction_scale_m=scale(1, dir_gradient), curvature_m_inv=curvature,
                 curvature_scale_m=scale(1, curvature), epsilon=epsilon,
                 epsilon_direction=eps_direction, epsilon_curvature=eps_curvature,
                 curvature_transit_indicator=transit, adiabatic_valid=adiabatic, gyro_valid=gyro,
                 samples_per_nominal_period=samples, nominal_phase_rad=nominal,
                 transported_gyro_phase_rad=phase, guiding_center_m=center, field_direction_step_rad=dir_angle,
                 direction_rate_over_omega=travel_rate, field_magnitude_gradient_T_m=dw,
                 grad_parallel_B_T_m=dot(dw, b))
    return props, {"gyro_candidates": cycles, "transported_phase_segments": len(segments),
                   "resolution_valid_fraction": float(np.mean(gyro)), "field_frame_floor_T": field.floor,
                   "gradient_probe_count": len(probes)}, weak, probes, j


def weak_events(t, x, p, weak, floor, cycles):
    strength = p["B_T"]
    result = []
    edges = np.r_[t[0], (t[1:]+t[:-1])/2, t[-1]]
    cycle_starts = np.array([c["start_s"] for c in cycles])
    cycle_ends = np.array([c["end_s"] for c in cycles])
    for a, end in intervals(weak):
        core = a + int(np.argmin(strength[a:end]))
        end_t, start_t = edges[end], edges[a]
        pad = max(20e-9, end_t-start_t)
        lo, hi = np.searchsorted(t, (start_t-pad, end_t+pad))
        def measures(section):
            return {key: float(np.median(values[np.isfinite(values)])) if np.isfinite(values).any() else None
                    for key in ("pitch_deg", "valid_mu_J_per_T")
                    if (values := p[key][section]).size}
        before = measures(slice(lo, a))
        after = measures(slice(end, hi))
        before_index = np.searchsorted(cycle_ends, start_t, side="right")-1
        after_index = np.searchsorted(cycle_starts, end_t)
        before_cycle = cycles[before_index] if before_index >= 0 else None
        after_cycle = cycles[after_index] if after_index < len(cycles) else None
        recovered = before_cycle is not None and after_cycle is not None
        result.append(dict(start_s=float(start_t), end_s=float(end_t), duration_s=float(end_t-start_t),
                           min_time_s=float(t[core]), min_field_T=float(strength[core]),
                           position_m=x[core].tolist(), minimum_index=core,
                           threshold_floor_encounter=bool(strength[core] <= floor),
                           before=before, after=after,
                           changes={key: after[key]-before[key] for key in before.keys() & after.keys()
                                    if before[key] is not None and after[key] is not None},
                           resolved_cycle_before=before_cycle, resolved_cycle_after=after_cycle,
                           recovery_candidate=recovered,
                           interval_touches_observation_edge=bool(a == 0 or end == len(t)),
                           retention_s=[float(t[lo]), float(t[min(hi, len(t)-1)])]))
    return result


def mirrors(t, x, p, sign_floor):
    results = reversals(p["parallel_mps"], t, x, deadband=sign_floor)
    for event in results:
        index, time = event["index"], event["time_s"]
        period = p["nominal_period_s"][index]
        a, b = np.searchsorted(t, [time-period, time+period])
        event["classification"] = "parallel_reversal_only"
        if not (np.isfinite(period) and t[0] <= time-period < time+period <= t[-1] and
                index-a >= 32 and b-index >= 32):
            event["reason"] = "insufficient_two_cycle_window"
            continue
        s, pre, post = slice(a, b), slice(a, index), slice(index, b)
        if not p["adiabatic_valid"][s].all():
            event["reason"] = "adiabaticity_not_established"
            continue
        strength = p["B_T"][pre]
        mu = p["valid_mu_J_per_T"][s]
        mu_range = float(np.ptp(mu)/max(np.mean(mu), np.finfo(float).tiny))
        left_v = np.mean(p["parallel_mps"][pre])
        right_v = np.mean(p["parallel_mps"][post])
        observed = (right_v-left_v)/(np.mean(t[post])-np.mean(t[pre]))
        weights = (1-np.abs(t[s]-time)/period).clip(0)
        predicted = np.average(-mu/MASS*p["grad_parallel_B_T_m"][s], weights=weights)
        mismatch = abs(predicted-observed)/max(abs(predicted), abs(observed), 1.)
        midpoint = len(strength)//2
        increase = float(np.mean(strength[midpoint:])-np.mean(strength[:midpoint]))
        nominal = p["nominal_phase_rad"]
        counts = ((nominal[index]-nominal[a])/TAU, (nominal[b-1]-nominal[index])/TAU)
        event.update(relative_mu_range=mu_range, approaching_field_increase_T=increase,
                     gyroaveraged_parallel_acceleration_mps2=float(observed),
                     mirror_force_acceleration_mps2=float(predicted), relative_force_mismatch=float(mismatch),
                     nominal_cycles_before_after=counts)
        if (mu_range <= .2 and increase > 0 and left_v*right_v < 0 and
                min(abs(left_v), abs(right_v)) > sign_floor and predicted*observed > 0 and
                mismatch <= .5 and all(.75 <= k <= 1.25 for k in counts)):
            event["classification"] = "adiabatic_mirror_candidate"
    return results


def circulation(t, x, v, valid, period=None):
    """Use 3D winding and repeated 3D position/velocity recurrences across valid blocks."""
    safe = valid & (norm(x) > RADIUS_FLOOR) & np.isfinite(x).all(axis=1)
    runs = []
    angular_path, net = 0., np.zeros(3)
    for a, stop in intervals(safe):
        if stop-a < 3:
            continue
        xx = x[a:stop]
        unit = xx/norm(xx)[:, None]
        w = np.cross(unit[:-1], unit[1:])
        angle = np.arctan2(norm(w), dot(unit[:-1], unit[1:]))
        cumulative = np.sum(divide(w*angle[:, None], norm(w)[:, None], norm(w)[:, None] > 0),
                            axis=0, where=norm(w)[:, None] > 0)
        angular_path += float(np.sum(angle))
        net += cumulative
        if norm(cumulative) < 3.5*np.pi:
            continue
        axis = cumulative/norm(cumulative)
        angular_axis = np.divide((w @ axis)*angle, norm(w), out=np.zeros(len(w)), where=norm(w)>0)
        winding = np.r_[0., np.cumsum(angular_axis)]
        scale = np.median(norm(xx))
        max_error = min(.01, .05*scale)
        for anchor in np.linspace(0, max(0, len(xx)//5), 5, dtype=int):
            delta = xx[anchor:]-xx[anchor]
            vx = v[a+anchor:stop]
            vu = vx[0]
            cos = divide(vx @ vu, norm(vx)*norm(vu), norm(vx)*norm(vu) > 0)
            distance = norm(delta)
            candidate_peaks = np.flatnonzero((distance[1:-1] <= distance[:-2]) &
                                             (distance[1:-1] < distance[2:]))+1
            rtimes, matches = [t[a+anchor]], []
            for cycle in (1, 2):
                k = candidate_peaks[(np.abs(winding[anchor+candidate_peaks] - winding[anchor] -
                                             cycle*TAU) <= .6) &
                                    (distance[candidate_peaks] <= max_error) &
                                    (cos[candidate_peaks] >= .98)]
                if not len(k):
                    break
                j = k[np.argmin(distance[k])]
                rtimes.append(t[a+anchor+j])
                matches.append(dict(time_s=float(rtimes[-1]), position_error_m=float(distance[j]),
                                    direction_cosine=float(cos[j])))
            if len(matches) != 2:
                continue
            periods = np.diff(rtimes)
            estimate = float(np.mean(periods))
            if periods.min() <= 0 or abs(periods[0]-periods[1])/estimate > .15:
                continue
            if period is not None and estimate < 3*np.median(period[a:stop]):
                continue
            runs.append(dict(axis=axis.tolist(), anchor_time_s=float(rtimes[0]), recurrences=matches,
                             period_s=estimate, radial_excursion_m=float(np.ptp(norm(xx))),
                             axial_excursion_m=float(np.ptp(xx @ axis))))
            break
    return dict(status="repeated_circulation_candidate_awaiting_refinement" if runs else "inconclusive",
                angular_path_rad=angular_path, net_winding_vector_rad=net.tolist(),
                end_to_start_angle_rad=float(np.arctan2(norm(np.cross(x[0], x[-1])), x[0] @ x[-1]))
                if safe[0] and safe[-1] else None, candidates=runs)


def analyze(trace, field):
    rr, radius, vr = radial(trace)
    p, gyro, weak, probes, jac = local(trace, field)
    t, x, v = trace.states[:, 0], trace.states[:, 1:4], trace.states[:, 4:7]
    strengths = p["B_T"]
    core = int(np.argmin(strengths))
    events = weak_events(t, x, p, weak, field.floor, gyro["gyro_candidates"])
    strong = np.maximum.reduce([p[k] for k in ("epsilon", "epsilon_direction", "epsilon_curvature",
                                                "curvature_transit_indicator")]) >= 1.
    nonadiabatic = weak_events(t, x, p, strong & ~weak, field.floor, gyro["gyro_candidates"])
    raw = circulation(t, x, v, np.ones(len(t), dtype=bool))
    center = p["guiding_center_m"]
    gc_v = np.full_like(center, np.nan)
    for lo, hi in intervals(p["gyro_valid"]):
        if hi-lo >= 3:
            gc_v[lo:hi] = np.gradient(center[lo:hi], t[lo:hi], axis=0)
    gc = circulation(t, center, gc_v, np.isfinite(gc_v).all(axis=1), p["nominal_period_s"])
    reference = float(strengths[0]) if strengths[0] > field.floor else None
    for name in ("epsilon", "epsilon_direction", "epsilon_curvature", "curvature_transit_indicator"):
        values = p[name][np.isfinite(p[name])]
        gyro["max_"+name] = float(np.max(values)) if len(values) else None
    summary = {**rr, **gyro, "minimum_field_T": float(strengths[core]), "minimum_field_idx": core,
               "minimum_field_position_m": x[core].tolist(), "minimum_field_time_s": float(t[core]),
               "initial_field_ratio_reference_T": reference,
               "min_field_ratio_to_launch": float(strengths[core]/reference) if reference else None,
               "weak_field_events": events, "strong_nonadiabatic_events_outside_weak_field": nonadiabatic,
               "weak_exposure_s": sum(e["duration_s"] for e in events),
               "nominal_gyrocycles": float(p["nominal_phase_rad"][-1]/TAU),
               "minimum_filament_clearance_m": float(trace.states[:, 11].min()),
               "parallel_reversals": mirrors(t, x, p, 1e-4*float(norm(v[0]))),
               "position_circulation": raw, "guiding_center_circulation": gc,
               "compound_motion_candidate": bool(any(
                   sum(c["start_s"] >= run["anchor_time_s"] and
                       c["end_s"] <= run["recurrences"][-1]["time_s"] for c in gyro["gyro_candidates"]) >= 2
                   for run in gc["candidates"]))}
    p.update(radius_m=radius, radial_velocity_mps=vr)
    return summary, p, probes, jac
