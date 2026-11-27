"""US state geography for the map types (choropleth, bubble map, connection map, cartogram, hexbin map).

- `states()` loads assets/geo/us-states.json (built by repo-root scripts/build-geo.py from
  us-atlas@3.0.1 states-albers-10m, ISC, see THIRD_PARTY_LICENSES.md). Paths live in the
  975×610 d3.geoAlbersUsa().scale(1300).translate([487.5, 305]) space.
- `project(lon, lat)` reimplements d3.geoAlbersUsa (lower-48 conic equal-area plus the
  Alaska and Hawaii insets) so city coordinates land where us-atlas draws them.
- `Fit` maps that space into a plot rectangle (uniform scale, centered).
- `lookup()` resolves a state given as FIPS, USPS abbreviation, or full name.
- `HEX_GRID` is a standard 51-tile US hex grid (50 states + DC).
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

from .. import svg
from ..ctx import SpecError

GEO_FILE = Path(__file__).resolve().parents[3] / "assets" / "geo" / "us-states.json"
BASE_W, BASE_H = 975.0, 610.0

# ---------------------------------------------------------------- projection (d3-geo port)


def _conic_equal_area_raw(phi0_deg: float, phi1_deg: float):
    """d3.geoConicEqualAreaRaw(y0, y1): (lambda, phi) radians -> unit-plane (x, y), y up."""
    sy0 = math.sin(math.radians(phi0_deg))
    n = (sy0 + math.sin(math.radians(phi1_deg))) / 2
    c = 1 + sy0 * (2 * n - sy0)
    r0 = math.sqrt(c) / n

    def raw(lam: float, phi: float) -> tuple[float, float]:
        r = math.sqrt(max(0.0, c - 2 * n * math.sin(phi))) / n
        lam *= n
        return r * math.sin(lam), r0 - r * math.cos(lam)

    return raw


class _Conic:
    """d3.geoConicEqualArea().parallels(p).rotate([rot, 0]).center(center).scale(k).translate(t)."""

    def __init__(self, parallels, rotate_lambda, center, scale, translate, extent):
        self.raw = _conic_equal_area_raw(*parallels)
        self.dlam = math.radians(rotate_lambda)
        self.k = scale
        cx, cy = self.raw(math.radians(center[0]), math.radians(center[1]))
        # d3 recenter(): the center is projected by the raw projection (no rotation), then
        # translate is shifted so that point lands on `translate`.
        self.tx = translate[0] - scale * cx
        self.ty = translate[1] + scale * cy
        self.extent = extent  # ((x0, y0), (x1, y1)) clip extent, as in d3.geoAlbersUsa

    def __call__(self, lon: float, lat: float) -> tuple[float, float]:
        lam = math.radians(lon) + self.dlam
        if lam > math.pi:
            lam -= 2 * math.pi
        elif lam < -math.pi:
            lam += 2 * math.pi
        x, y = self.raw(lam, math.radians(lat))
        return self.tx + self.k * x, self.ty - self.k * y

    def inside(self, x: float, y: float) -> bool:
        (x0, y0), (x1, y1) = self.extent
        return x0 <= x <= x1 and y0 <= y <= y1


def _albers_usa(k: float = 1300.0, tx: float = 487.5, ty: float = 305.0):
    lower48 = _Conic((29.5, 45.5), 96, (-0.6, 38.7), k, (tx, ty),
                     ((tx - 0.455 * k, ty - 0.238 * k), (tx + 0.455 * k, ty + 0.238 * k)))
    alaska = _Conic((55, 65), 154, (-2, 58.5), k * 0.35, (tx - 0.307 * k, ty + 0.201 * k),
                    ((tx - 0.425 * k, ty + 0.120 * k), (tx - 0.214 * k, ty + 0.234 * k)))
    hawaii = _Conic((8, 18), 157, (-3, 19.9), k, (tx - 0.205 * k, ty + 0.212 * k),
                    ((tx - 0.214 * k, ty + 0.166 * k), (tx - 0.115 * k, ty + 0.234 * k)))
    return lower48, alaska, hawaii


_PROJ = _albers_usa()


def project(lon: float, lat: float) -> tuple[float, float] | None:
    """lon/lat (degrees) -> (x, y) in the 975×610 us-atlas space; None outside every inset (as d3)."""
    for p in _PROJ:
        x, y = p(float(lon), float(lat))
        if p.inside(x, y):
            return x, y
    return None


def great_circle(lon0, lat0, lon1, lat1, n: int = 48) -> list[tuple[float, float]]:
    """Points along the great circle between two lon/lat positions (slerp)."""
    def vec(lon, lat):
        lo, la = math.radians(lon), math.radians(lat)
        return math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)
    a, b = vec(lon0, lat0), vec(lon1, lat1)
    dot = max(-1.0, min(1.0, sum(p * q for p, q in zip(a, b))))
    omega = math.acos(dot)
    out = []
    for i in range(n + 1):
        t = i / n
        if omega < 1e-9:
            v = a
        else:
            s = math.sin(omega)
            f0, f1 = math.sin((1 - t) * omega) / s, math.sin(t * omega) / s
            v = tuple(f0 * p + f1 * q for p, q in zip(a, b))
        out.append((math.degrees(math.atan2(v[1], v[0])), math.degrees(math.atan2(v[2], math.hypot(v[0], v[1])))))
    return out


# ---------------------------------------------------------------- state geometry


@lru_cache(maxsize=1)
def _load() -> dict:
    if not GEO_FILE.is_file():
        raise SpecError(f"map geometry missing: {GEO_FILE} (run scripts/build-geo.py from the repo root)")
    return json.loads(GEO_FILE.read_text(encoding="utf-8"))


def states() -> dict:
    """{fips: {"name", "abbr", "path", "centroid"}} for 50 states + DC."""
    return _load()["states"]


def bbox() -> tuple[float, float, float, float]:
    return tuple(_load()["bbox"])


@lru_cache(maxsize=1)
def _index() -> dict:
    idx = {}
    for fips, s in states().items():
        for key in (fips, str(int(fips)), s["abbr"].upper(), s["name"].upper()):
            idx[key] = fips
    return idx


def lookup(key, field: str = "state") -> str:
    """FIPS ('06' or 6), abbreviation ('CA') or name ('California') -> FIPS; SpecError otherwise."""
    k = str(key).strip().upper()
    fips = _index().get(k)
    if fips is None:
        raise SpecError(f"{field} {key!r} is not a US state: use a two-letter abbreviation ('CA'), "
                        f"a full name ('California') or a FIPS code ('06')")
    return fips


_NUM_RE = re.compile(r"[MLZ]|-?\d+(?:\.\d+)?")


def path_rings(d: str) -> list[list[tuple[float, float]]]:
    """Parse an 'Mx,yLx,y…Z' path (as written by build-geo.py) into rings."""
    rings, cur, nums = [], [], []
    for tok in _NUM_RE.findall(d):
        if tok in "MLZ":
            if tok == "M" and cur:
                rings.append(cur)
                cur = []
            if tok == "Z" and cur:
                rings.append(cur)
                cur = []
            continue
        nums.append(float(tok))
        if len(nums) == 2:
            cur.append((nums[0], nums[1]))
            nums = []
    if cur:
        rings.append(cur)
    return rings


def point_in_rings(x: float, y: float, rings) -> bool:
    """Even-odd ray casting across every ring (holes and multipolygons handled)."""
    inside = False
    for ring in rings:
        n = len(ring)
        j = n - 1
        for i in range(n):
            xi, yi = ring[i]
            xj, yj = ring[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
                inside = not inside
            j = i
    return inside


def state_at(x: float, y: float) -> str | None:
    for fips, s in states().items():
        if point_in_rings(x, y, path_rings(s["path"])):
            return fips
    return None


KNOWN_CITIES = [
    # (name, lon, lat, state abbr): used by build-geo.py to verify project() against us-atlas
    ("New York", -74.006, 40.7128, "NY"), ("Los Angeles", -118.2437, 34.0522, "CA"),
    ("Chicago", -87.6298, 41.8781, "IL"), ("Houston", -95.3698, 29.7604, "TX"),
    ("Denver", -104.9903, 39.7392, "CO"), ("Seattle", -122.3321, 47.6062, "WA"),
    ("Atlanta", -84.388, 33.749, "GA"), ("Phoenix", -112.074, 33.4484, "AZ"),
    ("Minneapolis", -93.265, 44.9778, "MN"), ("Salt Lake City", -111.891, 40.7608, "UT"),
    ("Nashville", -86.7816, 36.1627, "TN"), ("Orlando", -81.3792, 28.5383, "FL"),
    ("Kansas City", -94.5786, 39.0997, "MO"), ("Boise", -116.2023, 43.615, "ID"),
    ("Anchorage", -149.9003, 61.2181, "AK"), ("Fairbanks", -147.7164, 64.8378, "AK"),
    ("Hilo", -155.09, 19.7241, "HI"), ("Mauna Kea", -155.468, 19.8207, "HI"),
]


def verify_projection() -> list[str]:
    """Every known city must project inside its own state's polygon. Returns failures."""
    by_abbr = {s["abbr"]: s for s in states().values()}
    fails = []
    for name, lon, lat, abbr in KNOWN_CITIES:
        p = project(lon, lat)
        if p is None:
            fails.append(f"{name}: outside every projection inset")
            continue
        if not point_in_rings(p[0], p[1], path_rings(by_abbr[abbr]["path"])):
            got = state_at(*p)
            fails.append(f"{name} ({lon}, {lat}) -> ({p[0]:.1f}, {p[1]:.1f}) is not inside {abbr} "
                         f"(lands in {states()[got]['abbr'] if got else 'no state'})")
    return fails


# ---------------------------------------------------------------- fitting into a plot rect


class Fit:
    """Uniform scale + translate from the 975×610 space (data bbox) into a plot rect."""

    def __init__(self, rect, pad: float = 0.0, box=None, align: str = "center"):
        x0, y0, x1, y1 = box or bbox()
        bw, bh = x1 - x0, y1 - y0
        self.s = min((rect.w - 2 * pad) / bw, (rect.h - 2 * pad) / bh)
        slack = rect.w - bw * self.s
        off = {"left": pad, "right": slack - pad}.get(align, slack / 2)
        self.tx = rect.x + off - x0 * self.s
        self.ty = rect.y + (rect.h - bh * self.s) / 2 - y0 * self.s
        self.x0 = rect.x + off
        self.y0 = rect.y + (rect.h - bh * self.s) / 2
        self.x1 = self.x0 + bw * self.s
        self.y1 = self.y0 + bh * self.s

    def __call__(self, x: float, y: float) -> tuple[float, float]:
        return self.tx + x * self.s, self.ty + y * self.s

    def lonlat(self, lon, lat) -> tuple[float, float] | None:
        p = project(lon, lat)
        return None if p is None else self(*p)

    @property
    def transform(self) -> str:
        return f"translate({svg.num(self.tx)},{svg.num(self.ty)}) scale({self.s:.5f})"


def state_paths(ctx, fit: Fit, fill_for, stroke_role: str = "paper", stroke_width: float = 0.75,
                title_for=None, extra_for=None) -> str:
    """One <path> per state inside a transformed group; strokes stay `stroke_width` px on screen."""
    out = []
    for fips, s in sorted(states().items()):
        kids = svg.title(title_for(fips, s)) if title_for else None
        extra = extra_for(fips, s) if extra_for else {}
        out.append(svg.el("path", kids, d=s["path"], fill=fill_for(fips, s), stroke=ctx.c(stroke_role),
                          stroke_width=stroke_width, vector_effect="non-scaling-stroke",
                          stroke_linejoin="round", **extra))
    return svg.g(out, transform=fit.transform, class_="states")


def lonlat_field(row: dict, names: tuple[str, ...], slug: str, i: int) -> float:
    for n in names:
        if n in row and row[n] is not None:
            try:
                return float(row[n])
            except (TypeError, ValueError) as exc:
                raise SpecError(f"{slug}: row {i} {n} = {row[n]!r} is not a number") from exc
    raise SpecError(f"{slug}: row {i} has no {' / '.join(names)}; give decimal degrees")


# ---------------------------------------------------------------- hex tile grid
# Pointy-top hexes in offset rows; odd rows shift right by half a tile. (col, row).
HEX_GRID = {
    "AK": (0, 0), "ME": (11, 0),
    "VT": (9, 1), "NH": (10, 1),
    "WA": (1, 2), "ID": (2, 2), "MT": (3, 2), "ND": (4, 2), "MN": (5, 2), "WI": (6, 2), "MI": (8, 2),
    "NY": (9, 2), "MA": (10, 2),
    "OR": (1, 3), "NV": (2, 3), "WY": (3, 3), "SD": (4, 3), "IA": (5, 3), "IL": (6, 3), "IN": (7, 3),
    "OH": (8, 3), "PA": (9, 3), "CT": (10, 3), "RI": (11, 3),
    "CA": (1, 4), "UT": (2, 4), "CO": (3, 4), "NE": (4, 4), "MO": (5, 4), "KY": (6, 4), "WV": (7, 4),
    "VA": (8, 4), "MD": (9, 4), "NJ": (10, 4),
    "AZ": (2, 5), "NM": (3, 5), "KS": (4, 5), "AR": (5, 5), "TN": (6, 5), "NC": (7, 5), "SC": (8, 5),
    "DC": (9, 5), "DE": (10, 5),
    "OK": (4, 6), "LA": (5, 6), "MS": (6, 6), "AL": (7, 6), "GA": (8, 6),
    "HI": (0, 7), "TX": (4, 7), "FL": (8, 7),
}
