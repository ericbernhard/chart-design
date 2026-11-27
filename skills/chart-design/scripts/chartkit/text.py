"""Text measurement estimates (no font files needed).

Per-character advance in em, tuned to Inter / IBM Plex Mono / Newsreader with
slack so system fallbacks still fit. Used by layout and by self_check.py.
"""
from __future__ import annotations

import unicodedata

_ADVANCE = {"sans": 0.58, "mono": 0.61, "serif": 0.50}
_NARROW = set("iljtf.,:;'|!()[] ")
_WIDE = set("mwMWQ@%")


def width(s: str, size: float, family: str = "sans", weight: int = 400, tracking: float = 0.0) -> float:
    base = _ADVANCE.get(family, 0.58)
    total = 0.0
    for ch in str(s):
        if unicodedata.combining(ch):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            total += 1.0
        elif family == "mono":
            total += base
        elif ch in _NARROW:
            total += base * 0.55
        elif ch in _WIDE or ch.isupper():
            total += base * 1.22
        else:
            total += base
    w = total * size + tracking * size * max(0, len(str(s)) - 1)
    if weight >= 600:
        w *= 1.05
    return w


def wrap(s: str, max_width: float, size: float, family: str = "sans", max_lines: int = 3) -> list[str]:
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if width(trial, size, family) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = truncate(lines[-1] + "…", max_width, size, family)
    return lines


def truncate(s: str, max_width: float, size: float, family: str = "sans") -> str:
    s = str(s)
    if width(s, size, family) <= max_width:
        return s
    while s and width(s + "…", size, family) > max_width:
        s = s[:-1]
    return s.rstrip() + "…"
