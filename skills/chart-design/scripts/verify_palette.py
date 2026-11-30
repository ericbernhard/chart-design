#!/usr/bin/env python3
"""Validate the style guide's palette: contrast per role, and series separation under color-vision deficiency.

  python3 scripts/verify_palette.py [--style path/to/style-guide.md]

Contrast (WCAG 2.x, translucent colors composited first), in both skins:
  text roles  ink, muted, soft, accent, link,
              positive, negative                   ≥ 4.5:1 on paper and on paper-2
  mark roles  muted, accent, series-1..6           ≥ 3:1 on paper
  ramps       strongest stop of seq / seq-alt      ≥ 3:1 on paper
Separation (CIE76 ΔE in Lab), in both skins:
  every pair of series-1..6 and accent             ≥ 12 for normal vision
                                                    ≥ 6 under deuteranopia, protanopia, tritanopia (Machado 2009, severity 1)
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chartkit import color  # noqa: E402
from chartkit.theme import load_theme  # noqa: E402

CVD = {
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gamma(c):
    c = max(0.0, min(1.0, c))
    return 255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(hexcolor: str, kind: str) -> str:
    r, g, b, _ = color.parse(hexcolor)
    lin = (_lin(r), _lin(g), _lin(b))
    m = CVD[kind]
    out = [sum(m[i][j] * lin[j] for j in range(3)) for i in range(3)]
    return color.to_hex(tuple(_gamma(v) for v in out))


def lab(hexcolor: str):
    r, g, b, _ = color.parse(hexcolor)
    R, G, B = _lin(r), _lin(g), _lin(b)
    x = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047
    y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116  # noqa: E731
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: str, b: str) -> float:
    la, lb = lab(a), lab(b)
    return sum((p - q) ** 2 for p, q in zip(la, lb)) ** 0.5


def check(style: str | None) -> list[str]:
    errs = []
    for mode in ("light", "dark"):
        t = load_theme(mode, style)
        paper, paper2 = t.c("paper"), t.c("paper-2")
        for role in ("ink", "muted", "soft", "accent", "link", "positive", "negative"):
            for bg_name, bg in (("paper", paper), ("paper-2", paper2)):
                r = color.contrast(t.c(role), bg)
                if r < 4.5:
                    errs.append(f"{mode}: `{role}` as text on {bg_name} is {r:.2f}:1 (needs 4.5)")
        for role in ("muted", "accent", *(f"series-{i}" for i in range(1, 7))):
            r = color.contrast(t.c(role), paper)
            if r < 3:
                errs.append(f"{mode}: `{role}` as a mark on paper is {r:.2f}:1 (needs 3)")
        for ramp in ("seq", "seq-alt"):
            stops = t.ramp(ramp)
            strongest = max(color.contrast(s, paper) for s in (stops[0], stops[-1]))
            if strongest < 3:
                errs.append(f"{mode}: `{ramp}` strongest stop is {strongest:.2f}:1 on paper (needs 3)")
        named = {f"series-{i}": t.c(f"series-{i}") for i in range(1, 7)}
        named["accent"] = t.c("accent")
        for (n1, c1), (n2, c2) in itertools.combinations(named.items(), 2):
            d = delta_e(c1, c2)
            if d < 12:
                errs.append(f"{mode}: `{n1}` vs `{n2}` ΔE {d:.1f} (needs 12)")
            for kind in CVD:
                d = delta_e(simulate(c1, kind), simulate(c2, kind))
                if d < 6:
                    errs.append(f"{mode}: `{n1}` vs `{n2}` under {kind} ΔE {d:.1f} (needs 6)")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--style")
    a = ap.parse_args(argv)
    errs = check(a.style)
    for e in errs:
        print(f"FAIL {e}")
    if not errs:
        print("ok   palette clears every contrast and separation threshold in both skins")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
