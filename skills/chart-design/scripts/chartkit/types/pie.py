"""Pie: part-to-whole with at most four slices. Angle (and arc length) encodes share."""
from __future__ import annotations

import math

from .. import svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ._cat_common import mono_w, polar, sans_w, spread

META = {
    "slug": "pie",
    "name": "Pie chart",
    "family": "part-to-whole",
    "encoding": "angle",
    "best_for": "Two to four parts of one whole, when the share of the whole is the literal message",
    "read": "The full circle is the total; each wedge's angle is its share. The largest part starts at 12 o'clock and the rest follow clockwise.",
    "why": "When there are only two to four parts, the circle says 'these add up to one whole' faster than any other form, and halves and quarters read at a glance.",
    "watch": "Angle is a weak encoding (Cleveland rank 4): past four slices, or when two slices are close, readers can't rank them. Use a bar or stacked bar.",
}

MAX_SLICES = 4


def _slices(ctx):
    cats = [str(c) for c in ctx.values("x", cast=str)]
    vals = ctx.values("y")
    if not cats:
        raise SpecError("pie: `data` is empty")
    if len(set(cats)) != len(cats):
        raise SpecError("pie: categories in `encoding.x` repeat; one row per slice (aggregate first)")
    if any(v is None or v < 0 for v in vals):
        raise SpecError("pie: every value in `encoding.y` must be zero or positive; a pie can't show negatives (use a bar chart)")
    total = sum(vals)
    if total <= 0:
        raise SpecError("pie: values sum to zero; there is no whole to divide")
    if len(cats) > MAX_SLICES and not ctx.opt.get("allow_many_slices"):
        raise SpecError(f"pie: {len(cats)} slices; rule 4 (rules-framework A3) allows a pie only for ≤{MAX_SLICES} parts "
                        "when part-to-whole is the literal message. Use `bar` (sorted, with % labels) or "
                        "`stacked-bar`, or set options.allow_many_slices = true to override")
    pairs = list(zip(cats, vals))
    if ctx.opt.get("sort", "desc") == "desc":
        pairs.sort(key=lambda p: -p[1])
    return pairs, total


def render(ctx) -> None:
    pairs, total = _slices(ctx)
    inner = float(ctx.opt.get("donut", 0))
    if not 0 <= inner <= 0.8:
        raise SpecError(f"pie: options.donut = {inner!r}; use a ratio from 0 (pie) to 0.8")
    has_focus = any(ctx.is_focus(k) for k, _ in pairs)
    label_w = max(max(sans_w(k, FONT_LABEL), mono_w("100% · " + ctx.fmt(v), FONT_VALUE)) for k, v in pairs)
    top, bottom = 28, ctx.bottom_reserved() + 16
    avail_h = ctx.H - top - bottom
    R = min(avail_h / 2 - 22, (ctx.W - 2 * (label_w + 48)) / 2)
    cx, cy = ctx.W / 2, top + avail_h / 2
    if ctx.spec.get("annotations") and ctx.opt.get("align", "left") == "left":
        cx = 24 + label_w + 40 + R  # free the right side for callouts
    r0 = R * inner
    a = 0.0
    labels = {"start": [], "end": [], "middle": []}
    for i, (k, v) in enumerate(pairs):
        sweep = v / total * 2 * math.pi
        deg = v / total * 360
        if has_focus:
            fill = ctx.mark(k)
        else:
            fill = ctx.series(i)
        share = f"{v / total * 100:.0f}%"
        path = svg.arc_path(cx, cy, r0, R, a, a + sweep) if deg < 359.999 else None
        tip = svg.title(f"{k}: {v:g} of {total:g} ({v / total * 100:.2f}%)")
        if path:
            ctx.add(svg.el("path", tip, d=path, fill=fill, stroke=ctx.c("paper"), stroke_width=2,
                           stroke_linejoin="round", **ctx.angle_attrs(v, deg, "pie")))
        else:
            ctx.add(svg.el("circle", tip, cx=float(cx), cy=float(cy), r=float(R), fill=fill,
                           **ctx.angle_attrs(v, deg, "pie")))
        mid = a + sweep / 2
        lx, ly = polar(cx, cy, R + 16, mid)
        anchor = "start" if math.sin(mid) >= 0 else "end"
        labels[anchor].append((k, v, share, mid, lx, ly))
        if inner > 0.35 and deg >= 28:
            tx, ty = polar(cx, cy, (r0 + R) / 2, mid)
            ctx.add_overlay(ctx.mono(tx, ty + 4, share, size=FONT_VALUE, role=ctx.text_on(fill), anchor="middle",
                                     weight=500))
        a += sweep
    _labels(ctx, labels, cx, cy, R, top, ctx.H - bottom)


def _labels(ctx, labels, cx, cy, R, lo, hi) -> None:
    """Labels in two columns just outside the circle, joined to their wedges by elbow leaders."""
    for anchor, items in labels.items():
        if not items:
            continue
        ys = spread([(k, ly) for k, _, _, _, _, ly in items], 34, lo + 12, hi - 18)
        side = 1 if anchor == "start" else -1
        tx = cx + side * (R + 26)
        for k, v, share, mid, lx, ly in items:
            y = ys[k]
            focal = ctx.is_focus(k)
            ex, ey = polar(cx, cy, R + 3, mid)
            bx, by = polar(cx, cy, R + 12, mid)
            pts = [(ex, ey), (bx, by), (tx - side * 6, y - 4)]
            ctx.add(svg.el("polyline", points=" ".join(f"{svg.num(px)},{svg.num(py)}" for px, py in pts),
                           fill="none", stroke=ctx.c("rule-solid"), stroke_width=1))
            val = f"{share} · {ctx.fmt(v)}"
            ctx.add_overlay(ctx.label(tx, y - 4, k, role="accent" if focal else "ink", anchor=anchor))
            ctx.add_overlay(ctx.mono(tx, y + 11, val, size=FONT_VALUE, role="accent" if focal else "muted",
                                     anchor=anchor, weight=500))
            w = max(sans_w(k, FONT_LABEL), mono_w(val, FONT_VALUE))
            ctx.anchor(k, tx + side * (w + 6), y - 2)
