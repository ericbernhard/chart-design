#!/usr/bin/env python3
"""Lie-factor check: every encoded mark's drawn size is proportional to its value.

  python3 scripts/verify_marks.py chart.html [more.html ...]

Reads marks tagged by the renderer and re-measures them from their GEOMETRY
(not from any stored pixel value):
  data-enc="len-y"  rect height          ∝ |value|
  data-enc="len-x"  rect width           ∝ |value|
  data-enc="area"   circle πr², rect w·h ∝ value
  data-enc="angle"  data-sweep degrees   ∝ value, and a group's sweeps sum to ≤ 360
Marks sharing data-scale must share one ratio within ±5% (Tufte lie factor 0.95–1.05).
A chart with any length marks must declare data-baseline-zero="true" (rule 9).
"""
from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

TOL = 0.05
MIN_PX = 1.5  # sub-1.5px marks are dominated by coordinate rounding


def extract_svg(html: str) -> ET.Element:
    return extract_svgs(html)[0]


def extract_svgs(html: str) -> list[ET.Element]:
    """Every chart <svg> in the file (one for a chart page, one per panel on a dashboard)."""
    found = [m.group(0) for m in re.finditer(r"<svg\b.*?</svg>", html, re.S) if "data-chart-type" in m.group(0)]
    if not found:
        raise ValueError("no chart <svg data-chart-type> element")
    return [ET.fromstring(s) for s in found]


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1]


def measure(el: ET.Element) -> float | None:
    enc = el.get("data-enc")
    tag = _local(el.tag)
    f = lambda k: float(el.get(k, "0"))  # noqa: E731
    if enc == "len-y" and tag == "rect":
        return f("height")
    if enc == "len-x" and tag == "rect":
        return f("width")
    if enc == "area":
        if tag == "circle":
            return math.pi * f("r") ** 2
        if tag == "rect":
            return f("width") * f("height")
        if el.get("data-area"):
            return float(el.get("data-area"))
    if enc == "angle":
        measured = arc_sweep(el.get("d", "")) if tag == "path" else None
        return measured if measured is not None else float(el.get("data-sweep", "nan"))
    return None


_ARC_RE = re.compile(r"M\s*([-\d.]+)[ ,]+([-\d.]+)\s*(?:L\s*([-\d.]+)[ ,]+([-\d.]+)\s*)?"
                     r"A\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+[-\d.]+[ ,]+([01])[ ,]+([01])[ ,]+([-\d.]+)[ ,]+([-\d.]+)")


def arc_sweep(d: str) -> float | None:
    """Sweep in degrees of the first elliptical arc in a path, measured from its geometry.

    A pie wedge is `M center L start A r r 0 large sweep end`: the angle between the two
    radii comes from atan2 about the center, which stays exact near 180°. A ring segment
    has no center point in its path, so its angle comes from the chord and r
    (2·asin(c/2r)), with the large-arc flag saying which side of 180°.
    """
    m = _ARC_RE.match(d.strip())
    if not m:
        return None
    r, large, clockwise = float(m.group(5)), m.group(7) == "1", m.group(8) == "1"
    x1, y1 = float(m.group(9)), float(m.group(10))
    if r <= 0:
        return None
    if m.group(3) is not None:  # "M center L start A ..." (pie wedge)
        cx, cy = float(m.group(1)), float(m.group(2))
        x0, y0 = float(m.group(3)), float(m.group(4))
        a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
        ang = math.degrees(a1 - a0 if clockwise else a0 - a1) % 360  # SVG sweep 1 = clockwise on screen
        if ang < 1e-9 and large:
            ang = 360.0
        return ang
    x0, y0 = float(m.group(1)), float(m.group(2))
    chord = math.hypot(x1 - x0, y1 - y0)
    half = max(-1.0, min(1.0, chord / (2 * r)))
    ang = math.degrees(2 * math.asin(half))
    return 360 - ang if large else ang


def check(path: Path) -> list[str]:
    roots = extract_svgs(path.read_text(encoding="utf-8"))
    errors = []
    for k, root in enumerate(roots, 1):
        where = path.name if len(roots) == 1 else f"{path.name} panel {k}"
        errors += [e.replace(path.name, where, 1) for e in check_svg(root, path)]
    return errors


def check_svg(root: ET.Element, path: Path) -> list[str]:
    errors = []
    groups = defaultdict(list)
    has_len = False
    for el in root.iter():
        enc = el.get("data-enc")
        if not enc:
            continue
        v = float(el.get("data-v"))
        px = measure(el)
        if px is None:
            errors.append(f"{path.name}: <{_local(el.tag)} data-enc={enc}> cannot be measured")
            continue
        has_len = has_len or enc.startswith("len")
        groups[(enc.split("-")[0], el.get("data-scale", "default"))].append((v, px))
    for (kind, scale), marks in groups.items():
        ratios = [px / abs(v) for v, px in marks if abs(v) > 0 and px >= MIN_PX]
        zero_bad = [(v, px) for v, px in marks if v == 0 and px > 0.6]
        if zero_bad:
            errors.append(f"{path.name}: scale {scale!r}: value 0 drawn with size {zero_bad[0][1]:.2f}")
        if len(ratios) >= 2:
            lo, hi = min(ratios), max(ratios)
            if hi / lo > 1 + TOL:
                errors.append(f"{path.name}: scale {scale!r} ({kind}): lie factor {hi / lo:.3f} exceeds {1 + TOL:.2f}")
        if kind == "angle":
            total = sum(px for _, px in marks)
            if total > 360.05:  # coordinates are rounded to 0.01px
                errors.append(f"{path.name}: angle group {scale!r} sums to {total:.2f}°")
    if has_len and root.get("data-baseline-zero") != "true":
        errors.append(f"{path.name}: length-encoded marks but the value axis does not start at zero")
    return errors


def main(argv=None) -> int:
    paths = [Path(p) for p in (argv if argv is not None else sys.argv[1:])]
    if not paths:
        print(__doc__)
        return 2
    errors, marks = [], 0
    for p in paths:
        try:
            errors += check(p)
        except (ValueError, ET.ParseError) as exc:
            errors.append(f"{p.name}: {exc}")
    for e in errors:
        print(f"FAIL {e}")
    if not errors:
        print(f"ok   {len(paths)} file(s): every encoded mark is proportional to its value")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
