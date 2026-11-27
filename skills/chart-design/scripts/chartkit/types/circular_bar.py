"""Circular barplot: bars radiate from an inner ring; radial length from the ring encodes value."""
from __future__ import annotations

import math

from .. import svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Linear
from ._cat_common import mono_w, polar, sans_w

META = {
    "slug": "circular-bar",
    "name": "Circular barplot",
    "family": "ranking",
    "encoding": "radial length (wedges; not machine-verifiable)",
    "best_for": "A sorted ranking of 12-40 categories where a compact, striking shape matters more than exact comparison",
    "read": "Each bar starts at the inner ring and grows outward; its length beyond the ring is its value, read against the circular gridlines. Bars run clockwise from 12 o'clock, longest first.",
    "why": "It fits many categories into a square and reads as one shape, so the long head and short tail of a ranking show at a glance.",
    "watch": "Bars on a circle have no common baseline and outer bars look wider than inner ones, so exact comparison is weaker than a straight bar chart (rank 2-3, not 1). Use it for the overall shape, and use a bar chart when ranking is the point.",
    "size": "doc-tall",
}


def _pairs(ctx):
    cats = [str(c) for c in ctx.values("x", cast=str)]
    vals = ctx.values("y")
    if len(cats) < 3:
        raise SpecError("circular-bar: needs at least 3 categories in `data`")
    if len(set(cats)) != len(cats):
        raise SpecError("circular-bar: categories in `encoding.x` repeat; one row per category (aggregate first)")
    if any(v is None or v < 0 for v in vals):
        raise SpecError("circular-bar: values must be zero or positive; bars grow outward only (use a bar chart for negatives)")
    pairs = list(zip(cats, vals))
    order = ctx.opt.get("sort", "desc")
    if order not in ("desc", "asc", "none"):
        raise SpecError(f"circular-bar: options.sort = {order!r}; use 'desc', 'asc' or 'none'")
    if order != "none":
        pairs.sort(key=lambda p: -p[1] if order == "desc" else p[1])
    return pairs


def render(ctx) -> None:
    pairs = _pairs(ctx)
    n = len(pairs)
    lab_w = max(sans_w(k, FONT_LABEL - 1, 500) + 6 + mono_w(ctx.fmt(v), FONT_VALUE) for k, v in pairs)
    top, bottom = 24, ctx.bottom_reserved() + 12
    avail_h = ctx.H - top - bottom
    R = min(avail_h / 2 - 26, ctx.W / 2 - lab_w - 36)
    if R < 120:
        raise SpecError(f"circular-bar: labels leave too little room (radius {R:.0f}px); shorten category names or use size 'doc-wide'")
    cx, cy = ctx.W / 2, top + avail_h / 2
    r_in = R * float(ctx.opt.get("inner", 0.3))
    scale = Linear([0, max(v for _, v in pairs)], [0, R - r_in], zero=True, count=4)
    gap = 2 * math.pi / (n + 1.5) * 1.5           # empty wedge at 12 o'clock for the tick labels
    step = (2 * math.pi - gap) / n
    pad = step * 0.14

    for t in scale.ticks():
        rr = r_in + scale(t)
        ctx.add(svg.el("circle", cx=float(cx), cy=float(cy), r=float(rr), fill="none",
                       stroke=ctx.c("rule-solid") if t == 0 else ctx.c("rule"), stroke_width=1))
        if t > 0:
            ctx.add_overlay(ctx.mono(cx, cy - rr - 3, ctx.fmt(t), size=10, role="soft", anchor="middle"))

    placed: list[tuple[float, float, float, float]] = []
    for i, (k, v) in enumerate(pairs):
        a0 = gap / 2 + i * step + pad
        a1 = gap / 2 + (i + 1) * step - pad
        rr = r_in + scale(v)
        if v > 0:
            ctx.add(svg.el("path", svg.title(f"{k}: {v:g}"), d=svg.arc_path(cx, cy, r_in, rr, a0, a1),
                           fill=ctx.mark(k), data_v=f"{v:g}"))
        _label(ctx, cx, cy, k, v, rr, (a0 + a1) / 2, placed, R)
    title = ctx.opt.get("value_title")
    if title:
        ctx.add_overlay(ctx.label(cx, cy + 4, str(title).upper(), size=9, role="soft", anchor="middle", weight=500,
                                  family="mono", letter_spacing="0.12em"))


def _label(ctx, cx, cy, k, v, rr, mid, placed, R) -> None:
    """Name + value beyond the bar end; pushed outward along the radius until it clears earlier labels."""
    side = 1 if math.sin(mid) >= 0 else -1
    val = ctx.fmt(v)
    name_w = sans_w(k, FONT_LABEL - 1, 500)
    w = name_w + 6 + mono_w(val, FONT_VALUE)
    r = rr + 8
    while True:
        lx, ly = polar(cx, cy, r, mid)
        ly += 4 - 6 * math.cos(mid)
        box = (lx, lx + w) if side > 0 else (lx - w, lx)
        box = (*box, ly - 11, ly + 3)
        hit = any(box[0] < b[1] + 4 and b[0] < box[1] + 4 and box[2] < b[3] + 1 and b[2] < box[3] + 1 for b in placed)
        if not hit or r > R + 80:
            break
        r += 3
    placed.append(box)
    if r > rr + 12:
        ex, ey = polar(cx, cy, rr + 3, mid)
        ctx.add(svg.el("line", x1=float(ex), y1=float(ey), x2=float(lx - side * 3), y2=float(ly - 4),
                       stroke=ctx.c("rule-solid"), stroke_width=1))
    focal = ctx.is_focus(k)
    role, vrole = ("accent", "accent") if focal else ("ink", "muted")
    if side > 0:
        ctx.add_overlay(ctx.label(lx, ly, k, size=FONT_LABEL - 1, weight=500, role=role))
        ctx.add_overlay(ctx.mono(lx + name_w + 6, ly, val, size=FONT_VALUE, role=vrole, weight=500))
        ctx.anchor(k, lx + w + 6, ly - 4)
    else:
        ctx.add_overlay(ctx.mono(lx, ly, val, size=FONT_VALUE, role=vrole, anchor="end", weight=500))
        ctx.add_overlay(ctx.label(lx - mono_w(val, FONT_VALUE) - 6, ly, k, size=FONT_LABEL - 1, weight=500,
                                  role=role, anchor="end"))
        ctx.anchor(k, lx - w - 6, ly - 4)
