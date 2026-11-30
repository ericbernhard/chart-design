"""Color math: parsing, compositing, WCAG contrast, ramp interpolation."""
from __future__ import annotations

import math

import re

_RGBA_RE = re.compile(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)")


def parse(color: str) -> tuple[float, float, float, float]:
    """Return (r, g, b, a) with r/g/b in 0..255 and a in 0..1."""
    c = color.strip().lower()
    if c.startswith("#"):
        h = c[1:]
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        if len(h) not in (6, 8):
            raise ValueError(f"bad hex color {color!r}")
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return float(r), float(g), float(b), a
    m = _RGBA_RE.match(c)
    if not m:
        raise ValueError(f"unsupported color {color!r}")
    a = float(m[4]) if m[4] is not None else 1.0
    return float(m[1]), float(m[2]), float(m[3]), a


def to_hex(rgb) -> str:
    r, g, b = (max(0, min(255, round(v))) for v in rgb[:3])
    return f"#{r:02x}{g:02x}{b:02x}"


def composite(fg: str, bg: str) -> str:
    fr, fg_, fb, fa = parse(fg)
    br, bg_, bb, _ = parse(bg)
    return to_hex((fr * fa + br * (1 - fa), fg_ * fa + bg_ * (1 - fa), fb * fa + bb * (1 - fa)))


def with_alpha(color: str, alpha: float) -> str:
    r, g, b, _ = parse(color)
    return f"rgba({int(r)},{int(g)},{int(b)},{alpha:g})"


def _lin(v: float) -> float:
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def luminance(color: str) -> float:
    r, g, b, _ = parse(color)
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast(fg: str, bg: str) -> float:
    """WCAG 2.x contrast ratio; a translucent fg is composited over bg first."""
    if parse(fg)[3] < 1:
        fg = composite(fg, bg)
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def text_on(fill: str, dark: str, light: str, bg: str | None = None) -> str:
    """Pick whichever of two text colors reads better on `fill`."""
    if bg and parse(fill)[3] < 1:
        fill = composite(fill, bg)
    return dark if contrast(dark, fill) >= contrast(light, fill) else light


def interpolate(stops: list[str], t: float) -> str:
    """Piecewise-linear interpolation across hex stops (t in 0..1)."""
    if not stops:
        raise ValueError("empty ramp")
    t = max(0.0, min(1.0, t))
    if len(stops) == 1:
        return stops[0]
    pos = t * (len(stops) - 1)
    i = min(int(pos), len(stops) - 2)
    f = pos - i
    a, b = parse(stops[i]), parse(stops[i + 1])
    return to_hex(tuple(a[k] + (b[k] - a[k]) * f for k in range(3)))


def lch(color: str) -> tuple[float, float, float]:
    """CIE LCh (D65): lightness, chroma, hue in degrees."""
    r, g, b, _ = parse(color)
    R, G, B = (_lin(v) for v in (r, g, b))
    x = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047
    y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116  # noqa: E731
    fx, fy, fz = f(x), f(y), f(z)
    L, a, bb = 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def same_hue(c1: str, c2: str, within: float = 18.0) -> bool:
    """True when two chromatic colors sit within `within` degrees of hue (greys never match)."""
    _, ch1, h1 = lch(c1)
    _, ch2, h2 = lch(c2)
    if ch1 < 12 or ch2 < 12:
        return False
    d = abs(h1 - h2) % 360
    return min(d, 360 - d) < within
