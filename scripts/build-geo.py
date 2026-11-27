#!/usr/bin/env python3
"""One-off: build skills/chart-design/assets/geo/us-states.json from us-atlas TopoJSON.

  curl -sSL -o /some/scratch/states-albers-10m.json \\
       https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-albers-10m.json
  python3 scripts/build-geo.py /some/scratch/states-albers-10m.json

The input (ISC, Mike Bostock; Census cartographic boundaries) is already projected with
d3.geoAlbersUsa().scale(1300).translate([487.5, 305]) into a 975×610 space. This script
parses it as JSON only, decodes the quantized delta-encoded arcs, stitches each state's
rings, writes SVG path strings (1 decimal) and area-weighted centroids, then checks that
chartkit's projection drops known cities inside their own states.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "chart-design"
OUT = SKILL / "assets" / "geo" / "us-states.json"
MAX_BYTES = 250_000

ABBR = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT", "10": "DE",
    "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL", "18": "IN", "19": "IA",
    "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD", "25": "MA", "26": "MI", "27": "MN",
    "28": "MS", "29": "MO", "30": "MT", "31": "NE", "32": "NV", "33": "NH", "34": "NJ", "35": "NM",
    "36": "NY", "37": "NC", "38": "ND", "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI",
    "45": "SC", "46": "SD", "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA",
    "54": "WV", "55": "WI", "56": "WY",
}


def decode_arcs(topo: dict) -> list[list[tuple[float, float]]]:
    t = topo.get("transform")
    sx, sy = (t["scale"] if t else (1, 1))
    tx, ty = (t["translate"] if t else (0, 0))
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for p in arc:
            if t:
                x += p[0]
                y += p[1]
                pts.append((x * sx + tx, y * sy + ty))
            else:
                pts.append((p[0], p[1]))
        arcs.append(pts)
    return arcs


def ring(arcs, idxs) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for i in idxs:
        pts = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(pts if not out else pts[1:])  # shared endpoint between consecutive arcs
    return out


def polygons(geom: dict, arcs) -> list[list[list[tuple[float, float]]]]:
    if geom["type"] == "Polygon":
        return [[ring(arcs, r) for r in geom["arcs"]]]
    if geom["type"] == "MultiPolygon":
        return [[ring(arcs, r) for r in poly] for poly in geom["arcs"]]
    raise ValueError(f"unexpected geometry type {geom['type']!r}")


def simplify(pts, tol: float):
    """Ramer–Douglas–Peucker on a closed ring (keeps at least 4 points)."""
    if tol <= 0 or len(pts) < 8:
        return pts

    def rdp(seg):
        if len(seg) < 3:
            return seg
        (x0, y0), (x1, y1) = seg[0], seg[-1]
        dx, dy = x1 - x0, y1 - y0
        norm = (dx * dx + dy * dy) ** 0.5 or 1e-12
        best, idx = 0.0, 0
        for k in range(1, len(seg) - 1):
            px, py = seg[k]
            d = abs(dy * px - dx * py + x1 * y0 - y1 * x0) / norm
            if d > best:
                best, idx = d, k
        if best <= tol:
            return [seg[0], seg[-1]]
        return rdp(seg[:idx + 1])[:-1] + rdp(seg[idx:])

    half = len(pts) // 2
    out = rdp(pts[:half + 1])[:-1] + rdp(pts[half:])
    return out if len(out) >= 4 else pts


def fmt(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def path_d(rings) -> str:
    parts = []
    for r in rings:
        pts = []
        last = None
        for x, y in r:
            p = (fmt(x), fmt(y))
            if p != last:
                pts.append(p)
                last = p
        if len(pts) >= 3:
            parts.append("M" + "L".join(f"{a},{b}" for a, b in pts) + "Z")
    return "".join(parts)


def centroid(polys) -> tuple[float, float]:
    """Area-weighted centroid of all rings (holes subtract by their opposite winding)."""
    a_sum = cx = cy = 0.0
    for poly in polys:
        for r in poly:
            for k in range(len(r)):
                x0, y0 = r[k]
                x1, y1 = r[(k + 1) % len(r)]
                cross = x0 * y1 - x1 * y0
                a_sum += cross
                cx += (x0 + x1) * cross
                cy += (y0 + y1) * cross
    if abs(a_sum) < 1e-9:
        r = polys[0][0]
        return sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
    return cx / (3 * a_sum), cy / (3 * a_sum)


def build(src: Path, tol: float) -> dict:
    topo = json.loads(src.read_text(encoding="utf-8"))
    if topo.get("type") != "Topology" or "states" not in topo.get("objects", {}):
        raise SystemExit(f"{src}: not a us-atlas states topology")
    arcs = decode_arcs(topo)
    out, xs, ys = {}, [], []
    for g in topo["objects"]["states"]["geometries"]:
        fips = str(g["id"]).zfill(2)
        if fips not in ABBR:
            raise SystemExit(f"unexpected state id {fips!r}")
        polys = polygons(g, arcs)
        simple = [[simplify(r, tol) for r in poly] for poly in polys]
        for poly in simple:
            for r in poly:
                xs.extend(p[0] for p in r)
                ys.extend(p[1] for p in r)
        cxy = centroid(polys)
        out[fips] = {
            "name": str(g.get("properties", {}).get("name", ABBR[fips])),
            "abbr": ABBR[fips],
            "path": path_d([r for poly in simple for r in poly]),
            "centroid": [round(cxy[0], 1), round(cxy[1], 1)],
        }
    if len(out) != 51:
        raise SystemExit(f"expected 51 states incl. DC, got {len(out)}")
    return {
        "source": "us-atlas@3.0.1 states-albers-10m.json (ISC, Mike Bostock); US Census Bureau cartographic "
                  "boundaries (public domain). d3.geoAlbersUsa().scale(1300).translate([487.5, 305]), 975x610.",
        "width": 975, "height": 610,
        "bbox": [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)],
        "states": dict(sorted(out.items())),
    }


def check_projection() -> list[str]:
    sys.path.insert(0, str(SKILL / "scripts"))
    from chartkit.types import _geo  # noqa: E402

    _geo._load.cache_clear()
    return _geo.verify_projection()


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(__doc__)
        return 2
    src = Path(args[0])
    tol = 0.0
    while True:
        data = build(src, tol)
        text = json.dumps(data, separators=(",", ":"))
        if len(text.encode()) <= MAX_BYTES:
            break
        tol = 0.15 if tol == 0 else tol * 1.6
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text.encode()) / 1024:.0f} KB, simplify tol {tol:g})")
    fails = check_projection()
    for f in fails:
        print(f"FAIL {f}")
    if fails:
        return 1
    print("ok   projection: every known city lands inside its own state")
    return 0


if __name__ == "__main__":
    sys.exit(main())
