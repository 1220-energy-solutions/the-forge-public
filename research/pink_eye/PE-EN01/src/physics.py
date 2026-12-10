"""Portable PE-EN01 geometry and field adapter for the released pilot inputs."""
import csv
from pathlib import Path
from types import SimpleNamespace

import magpylib
import numpy as np
from scipy.constants import mu_0

DATA = Path(__file__).resolve().parents[1] / "data"
MASS = 1.67262192369e-27
CHARGE = 1.602176634e-19
QM = CHARGE / MASS
X0 = np.array([0.3, 0., 0.])
HORIZON = 20e-6
BOUNDARY = .5
SINGULAR = 1e-6
CLOSE = 1e-3
COLUMNS = {"A": "L000_A_per_turn", "B": "L100_A_per_turn"}


class ResolutionError(Exception):
    pass


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return np.array([y*w-z*v, z*u-x*w, x*v-y*u])


class Field:
    def __init__(self, centers, axes, radii, currents):
        self.centers, self.axes, self.radii = centers, axes, radii
        self.currents = np.repeat(currents, 10)
        self.baseline = SimpleNamespace(cross=cross)
        self.anchor = SimpleNamespace(ResolutionError=ResolutionError)
        self.floor = float(np.linalg.norm(self.sample(X0)[0]))*1e-6

    def _coordinates(self, points):
        displacement = np.atleast_2d(points)[:, None, :] - self.centers
        axial = np.einsum("pli,li->pl", displacement, self.axes)
        plane = displacement - axial[:, :, None]*self.axes
        radius = np.sqrt(np.einsum("pli,pli->pl", plane, plane))
        clearance = np.hypot(radius - self.radii, axial).min(axis=1)
        return axial, plane, radius, clearance

    def sample(self, point):
        displacement = point - self.centers
        axial = np.einsum("ni,ni->n", displacement, self.axes)
        plane = displacement - axial[:, None]*self.axes
        radius = np.sqrt(np.einsum("ni,ni->n", plane, plane))
        clearance = float(np.hypot(radius-self.radii, axial).min())
        if clearance <= SINGULAR:
            raise ResolutionError("Field query within 1 µm of an ideal filament")
        hr, _, hz = magpylib.core.current_circle_Hfield(self.radii, radius, axial, self.currents)
        unit = np.divide(plane, radius[:, None], out=np.zeros_like(plane), where=radius[:, None] > 0)
        field = mu_0*np.sum(hr[:, None]*unit + hz[:, None]*self.axes, axis=0)
        if not np.all(np.isfinite(field)):
            raise ResolutionError("Nonfinite field result")
        return field, clearance

    def direct(self, points):
        points = np.atleast_2d(points)
        fields, distances = [], []
        for start in range(0, len(points), 256):
            axial, plane, radius, clearance = self._coordinates(points[start:start+256])
            if np.any(clearance <= SINGULAR):
                raise ResolutionError("Field query within 1 µm of an ideal filament")
            unit = np.divide(plane, radius[:, :, None], out=np.zeros_like(plane),
                             where=radius[:, :, None] > 0)
            shape = axial.shape
            hr, _, hz = magpylib.core.current_circle_Hfield(
                np.broadcast_to(self.radii, shape).ravel(), radius.ravel(), axial.ravel(),
                np.broadcast_to(self.currents, shape).ravel())
            field = np.sum(mu_0*(hr.reshape(shape)[:, :, None]*unit +
                                 hz.reshape(shape)[:, :, None]*self.axes), axis=1)
            if not np.all(np.isfinite(field)):
                raise ResolutionError("Nonfinite field result")
            fields.append(field)
            distances.append(clearance)
        return np.concatenate(fields), np.concatenate(distances)

    def push(self, x, v, h):
        midpoint = x + v*(h/2)
        field, clearance = self.sample(midpoint)
        t = QM*(h/2)*field
        s = 2*t/(1+t@t)
        vn = v+cross(v+cross(v, t), s)
        return midpoint+vn*(h/2), vn, field, clearance

    def clearance(self, points):
        return self._coordinates(points)[-1]

    def jacobian(self, points):
        """Central differences. Rows are field components, columns are directions."""
        points = np.atleast_2d(points)
        result = np.full((len(points), 3, 3), np.nan)
        for start in range(0, len(points), 256):
            section = slice(start, start+256)
            p = points[section]
            d = self.clearance(p)
            good = d > 2*SINGULAR
            if np.any(good):
                h = np.minimum(1e-5, d[good]/100)
                offsets = h[:, None, None]*np.concatenate((np.eye(3), -np.eye(3)))
                b, _ = self.direct((p[good, None, :]+offsets).reshape(-1, 3))
                b = b.reshape(-1, 6, 3)
                result[section][good] = ((b[:, :3]-b[:, 3:])/(2*h[:, None, None])).transpose(0, 2, 1)
        return result


def load_field(config):
    with (DATA/"loops.csv").open(newline="") as stream:
        loops = list(csv.DictReader(stream))
    with (DATA/"current_vectors.csv").open(newline="") as stream:
        currents = list(csv.DictReader(stream))
    if [int(r["assembly"]) for r in currents] != list(range(1, 33)):
        raise ValueError("Unexpected current table ordering")
    expected = [(i, j) for i in range(1, 33) for j in range(1, 11)]
    if [(int(r["assembly_id"]), int(r["turn_id"])) for r in loops] != expected:
        raise ValueError("Unexpected coil table ordering")
    centers = np.array([[float(r[k+"_m"]) for k in "xyz"] for r in loops])
    axes = np.array([[float(r["axis_"+k]) for k in "xyz"] for r in loops])
    radii = np.array([float(r["diameter_m"])/2 for r in loops])
    amps = np.array([float(r[COLUMNS[config]]) for r in currents])
    return Field(centers, axes, radii, amps)


def launch(row):
    return tuple(np.array([float(row[f"{a}{k}_{unit}"]) for k in "xyz"])
                 for a, unit in (("", "m"), ("v", "mps")))
