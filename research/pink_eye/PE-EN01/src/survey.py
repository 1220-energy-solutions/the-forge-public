"""Bounded independent field surveys, with local vector-root checks."""
import itertools

import numpy as np
from scipy.optimize import least_squares


def survey(fields):
    grid = np.array(list(itertools.product(np.linspace(-.48, .48, 25), repeat=3)))
    grid = grid[np.linalg.norm(grid, axis=1) <= .48 + 1e-12]
    results = {}
    for config, field in fields.items():
        safe = np.concatenate([field.clearance(p) for p in np.array_split(grid, 32)]) > .004
        points = grid[safe]
        b, _ = field.direct(points)
        norms = np.linalg.norm(b, axis=1)
        ranked = np.argsort(norms, kind="stable")
        seeds = []
        for i in ranked:
            x = points[i]
            if all(np.linalg.norm(x - s) >= .055 for s in seeds):
                seeds.append(x)
            if len(seeds) == 16:
                break
        roots = []
        refinements = []
        for seed in seeds:
            lo, hi = seed - .035, seed + .035

            def residual(x):
                # Search boxes extend beyond the spherical reporting domain.
                if field.clearance(x)[0] <= .001:
                    return np.full(3, .1)
                return field.sample(x)[0]

            fit = least_squares(residual, seed, bounds=(lo, hi), max_nfev=100,
                                ftol=1e-13, xtol=1e-13, gtol=1e-17)
            x = fit.x
            residual_t = float(np.linalg.norm(fit.fun))
            candidate = None
            if residual_t <= 1e-10 and np.linalg.norm(x) <= .48:
                j = field.jacobian(x)[0]
                singular = np.linalg.svd(j, compute_uv=False)
                # Re-evaluate the residual and local Jacobian using the batched sum.
                direct = float(np.linalg.norm(field.direct(x)[0]))
                candidate = {"position_m": x.tolist(), "residual_T": residual_t,
                             "batch_residual_T": direct, "singular_values_T_per_m": singular.tolist(),
                             "determinant": float(np.linalg.det(j)),
                             "classification": "isolated_root_candidate" if singular[-1] > 1e-7
                             else "degenerate_low_field_root_candidate"}
                if all(np.linalg.norm(x - p["position_m"]) > .002 for p in roots):
                    roots.append(candidate)
            refinements.append({"seed_position_m": seed.tolist(), "position_m": x.tolist(),
                                "residual_T": residual_t, "evaluations": fit.nfev,
                                "solver_success": bool(fit.success), "root_candidate": candidate})
        results[config] = {"grid_in_sphere": len(grid), "safe_grid_points": len(points),
                           "grid_minimum_T": float(norms[ranked[0]]),
                           "grid_minimum_position_m": points[ranked[0]].tolist(),
                           "refinements": refinements, "root_candidates": roots}
    return {"sphere_radius_m": .48, "grid_spacing_m": .04, "filament_grid_exclusion_m": .004,
            "refinement_half_width_m": .035, "grid_shape": [25, 25, 25],
            "scope": "Partial coverage. No topological degree test or exhaustive catalog.",
            "configurations": results}
