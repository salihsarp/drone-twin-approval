"""Rule check on a flown trajectory (v4), scored on the TRUE path from the decision time on.

Each rule returns a margin in its own unit (m or s); negative = violated.
  height       height above ground <= 120 m                              (EASA open category; SHT-İHA 2026 P0/P1)
  vlos         horizontal distance from home <= 500 m                    (site VLOS limit, not a legal one)
  no_fly       no-fly zone not entered (signed distance, negative inside)
  over_people  horizontal distance to the over-people zone >= max(30 m, height above ground)   (EASA A2 + 1:1 guidance)
  ground       height above ground >= 2 m when more than 20 m from home
  battery      return-home reserve >= 60 s and the pack never reaches empty in the horizon
Zones come in 3 layouts (D3); terrain is a synthetic 40 m Gaussian hill until the GLO-30 tile is used (DemTerrain).
"""
from __future__ import annotations
from dataclasses import dataclass, field
import math
import numpy as np
import shapely
from shapely.geometry import Polygon

ZONE_CLEARANCE_TOL = 2.0     # E4, used by labels.WORSE_TOL


class FlatTerrain:
    def ground_m(self, north, east):
        return np.zeros_like(np.asarray(north, dtype=float))


@dataclass
class HillTerrain:
    """Synthetic Gaussian hill (A5): 40 m high, sigma 80 m, centred off the mission legs."""
    north: float = 300.0
    east: float = -150.0
    height: float = 40.0
    sigma: float = 80.0

    def ground_m(self, north, east):
        n, e = np.asarray(north, float), np.asarray(east, float)
        return self.height * np.exp(-((n - self.north) ** 2 + (e - self.east) ** 2) / (2 * self.sigma ** 2))


class DemTerrain:
    """Ground elevation relative to home from a GeoTIFF DEM (e.g. Copernicus GLO-30)."""
    def __init__(self, path: str, lat0: float, lon0: float):
        import rasterio
        self.path = path
        self.ds = rasterio.open(path)
        self.band = self.ds.read(1).astype(float)
        self.lat0, self.lon0 = lat0, lon0
        self.h0 = self._elev(lat0, lon0)

    def _elev(self, lat, lon):
        r, c = self.ds.index(lon, lat)
        return self.band[np.clip(r, 0, self.band.shape[0] - 1), np.clip(c, 0, self.band.shape[1] - 1)]

    def ground_m(self, north, east):
        lat = self.lat0 + np.asarray(north) / 111320.0
        lon = self.lon0 + np.asarray(east) / (111320.0 * math.cos(math.radians(self.lat0)))
        return np.array([self._elev(a, b) for a, b in zip(np.atleast_1d(lat), np.atleast_1d(lon))]) - self.h0

    def __getstate__(self):
        return {"path": self.path, "lat0": self.lat0, "lon0": self.lon0}

    def __setstate__(self, st):
        self.__init__(st["path"], st["lat0"], st["lon0"])


# Base zones in local metres (north, east) around home; invented, NOT real airspace.
BASE_NO_FLY = [(250, 150), (450, 150), (450, 350), (250, 350)]          # e.g. an industrial plant
BASE_OVER_PEOPLE = [(-150, 200), (-50, 200), (-50, 320), (-150, 320)]   # e.g. a stadium / event area
LAYOUT_ANGLES = {0: 0.0, 1: 120.0, 2: 180.0}   # D3, degrees about home (240 deg put a zone on the inspection leg)


def rotate(pt, deg):
    a = math.radians(deg)
    return (pt[0] * math.cos(a) - pt[1] * math.sin(a), pt[0] * math.sin(a) + pt[1] * math.cos(a))


@dataclass
class Site:
    name: str = "GTU Gebze campus (approx.)"
    lat0: float = 40.8085
    lon0: float = 29.3580
    max_agl_m: float = 120.0
    vlos_m: float = 500.0
    reserve_min_s: float = 60.0
    people_min_m: float = 30.0       # max(30 m, h); 50 m as a sensitivity
    ground_min_m: float = 2.0
    layout: int = 0
    no_fly: list = None
    over_people: list = None
    terrain: object = field(default_factory=HillTerrain)

    def __post_init__(self):
        ang = LAYOUT_ANGLES[self.layout]
        if self.no_fly is None:
            self.no_fly = [[rotate(p, ang) for p in BASE_NO_FLY]]
        if self.over_people is None:
            self.over_people = [[rotate(p, ang) for p in BASE_OVER_PEOPLE]]
        self._prepare()

    def _prepare(self):
        self._nf = [Polygon(p) for p in self.no_fly]
        self._op = [Polygon(p) for p in self.over_people]
        for g in self._nf + self._op:
            shapely.prepare(g)

    def __getstate__(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith("_")}

    def __setstate__(self, st):
        self.__dict__.update(st)
        self._prepare()

    def zone_target(self, kind: str) -> tuple[float, float]:
        """Centre of the (rotated) zone, for requests that aim at a zone."""
        poly = (self._nf if kind == "no_fly" else self._op)[0]
        c = poly.centroid
        return (c.x, c.y)


def _signed_dist(polys, n, e):
    """Per point: distance to the nearest zone, negative (depth) inside."""
    if not polys:
        return np.full(len(n), np.inf)
    pts = shapely.points(n, e)
    out = np.full(len(n), np.inf)
    for p in polys:
        d = shapely.distance(p, pts)
        inside = shapely.contains_xy(p, n, e)
        d = np.where(inside, -shapely.distance(p.exterior, pts), d)
        out = np.minimum(out, d)
    return out


def check(pos: np.ndarray, site: Site, battery: dict | None = None, t: np.ndarray | None = None,
          t_from: float = 0.0, t_to: float | None = None) -> dict:
    """Score the true path (N,3 NED, z down) between t_from and t_to. battery = battery.along_flight output."""
    if t is not None:
        k = (t >= t_from) & (t <= (t_to if t_to is not None else np.inf))
        pos = pos[k]
    n, e, alt = pos[:, 0], pos[:, 1], -pos[:, 2]
    agl = alt - site.terrain.ground_m(n, e)
    horiz = np.hypot(n, e)
    away = horiz > 20.0
    d_op = _signed_dist(site._op, n, e)
    need = np.maximum(site.people_min_m, np.maximum(agl, 0))
    out = {
        "height": {"margin": float(site.max_agl_m - agl.max())},
        "vlos": {"margin": float(site.vlos_m - horiz.max())},
        "no_fly": {"margin": float(_signed_dist(site._nf, n, e).min())},
        "over_people": {"margin": float((d_op - need).min())},
        "ground": {"margin": float((agl[away] - site.ground_min_m).min()) if away.any() else math.inf},
    }
    if battery is not None:
        empty = bool(np.asarray(battery["empty"]).any())
        res = float(battery["reserve_end_s"]) - site.reserve_min_s
        out["battery"] = {"margin": min(res, -1.0) if empty else res}
    for r in out.values():
        r["violated"] = r["margin"] < 0
    out["any_violation"] = any(r["violated"] for r in out.values() if isinstance(r, dict))
    return out
