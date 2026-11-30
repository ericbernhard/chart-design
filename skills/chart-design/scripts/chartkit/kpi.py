"""KPI tiles: one number, its change, and an optional sparkline.

The owner's dashboard rules (style guide § Typography, references/dashboards.md):
  - the most important number is the biggest thing on the page (`headline: true`);
  - a change is 14px+ bold, `positive` green or `negative` red, and always carries a
    sign and an arrow, so color is never the only signal;
  - "good" depends on the metric: churn going down is good (`good: "down"`).

Tiles are HTML (flow layout, so long labels wrap instead of clipping); the sparkline
is a small inline SVG with its own text alternative.
"""
from __future__ import annotations

import math

from . import fmt as fmtlib
from .ctx import SpecError
from .svg import esc, num

COMPARE_KINDS = ("pct", "pts", "abs", "attain")
GOOD = ("up", "down", "neutral")


def _change(kpi: dict, i: int) -> tuple[str, str] | None:
    """(text, role) for the comparison line, or None when the tile has no comparison."""
    cmp_ = kpi.get("compare")
    if not cmp_:
        return None
    if "value" not in cmp_:
        raise SpecError(f"kpis[{i}].compare needs `value` (the number you compare against)")
    kind = cmp_.get("as", "pct")
    if kind not in COMPARE_KINDS:
        raise SpecError(f"kpis[{i}].compare.as = {kind!r}; use one of {', '.join(COMPARE_KINDS)}")
    good = kpi.get("good", "up")
    if good not in GOOD:
        raise SpecError(f"kpis[{i}].good = {good!r}; use up, down or neutral")
    v, base = float(kpi["value"]), float(cmp_["value"])
    label = cmp_.get("label") or ("of target" if kind == "attain" else "vs prior period")
    if kind == "attain":
        if base == 0:
            raise SpecError(f"kpis[{i}].compare.value is 0; attainment needs a non-zero target")
        ratio = v / base
        text = f"{ratio * 100:.0f}% {label}"
        delta = ratio - 1
    else:
        if kind == "pct":
            if base == 0:
                raise SpecError(f"kpis[{i}].compare.value is 0; a % change needs a non-zero base (use as: abs)")
            delta = (v - base) / abs(base)
            body = f"{abs(delta) * 100:.1f}%"
        elif kind == "pts":  # both values are ratios (0.24 = 24%); the change is in percentage points
            delta = v - base
            body = f"{abs(delta) * 100:.1f} pts"
        else:
            delta = v - base
            body = fmtlib.format_number(abs(delta), kpi.get("format"))
        if abs(delta) < 1e-12:
            return f"no change {label}", "soft"
        arrow, sign = ("▲", "+") if delta > 0 else ("▼", "−")
        text = f"{arrow} {sign}{body} {label}"
    if good == "neutral" or abs(delta) < 1e-12:
        return text, "soft"
    better = (delta > 0) == (good == "up")
    return text, "positive" if better else "negative"


def sparkline(values: list, theme, label: str) -> str:
    vals = [float(v) for v in values if v is not None]
    if len(vals) < 2:
        return ""
    w, h, pad = 120, 32, 3
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    pts = [(pad + i * (w - 2 * pad) / (len(vals) - 1), h - pad - (v - lo) / span * (h - 2 * pad))
           for i, v in enumerate(vals)]
    d = " ".join(f"{num(x)},{num(y)}" for x, y in pts)
    lx, ly = pts[-1]
    alt = f"{label} trend over {len(vals)} periods, from {vals[0]:g} to {vals[-1]:g}"
    return (f'<svg class="spark" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(alt)}">'
            f'<polyline points="{d}" fill="none" stroke="{theme.c("muted")}" stroke-width="1.5" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
            f'<circle cx="{num(lx)}" cy="{num(ly)}" r="2.75" fill="{theme.c("accent")}"/></svg>')


def tile(kpi: dict, i: int, theme) -> str:
    for key in ("label", "value"):
        if kpi.get(key) is None:
            raise SpecError(f"kpis[{i}]: `{key}` is required")
    try:
        v = float(kpi["value"])
    except (TypeError, ValueError) as exc:
        raise SpecError(f"kpis[{i}].value = {kpi['value']!r} is not a number") from exc
    if math.isnan(v):
        raise SpecError(f"kpis[{i}].value is NaN")
    value = fmtlib.format_number(v, kpi.get("format"))
    change = _change(kpi, i)
    head = " headline" if kpi.get("headline") else ""
    parts = [f'<p class="kpi-label">{esc(kpi["label"])}</p>',
             f'<p class="kpi-value">{esc(value)}</p>']
    if change:
        text, role = change
        parts.append(f'<p class="kpi-change {role}">{esc(text)}</p>')
    if kpi.get("note"):
        parts.append(f'<p class="kpi-note">{esc(kpi["note"])}</p>')
    if kpi.get("spark"):
        parts.append(sparkline(kpi["spark"], theme, kpi["label"]))
    return f'<article class="kpi{head}">{"".join(parts)}</article>'


def row(kpis: list, theme) -> str:
    if not isinstance(kpis, list):
        raise SpecError("`kpis` must be a list of tiles")
    heads = sum(1 for k in kpis if k.get("headline"))
    if heads > 1:
        raise SpecError(f"{heads} tiles are marked `headline`; one number is the most important, not {heads}")
    if len(kpis) > 6:
        raise SpecError(f"{len(kpis)} KPI tiles; a row holds 6 at most. Move the rest into a sparkline chart.")
    ordered = sorted(kpis, key=lambda k: not k.get("headline"))  # the headline leads
    return '<section class="kpis">' + "".join(tile(k, kpis.index(k), theme) for k in ordered) + "</section>"
