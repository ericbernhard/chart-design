"""Connected scatter: two numeric variables traced through time, one point per period, joined in order."""
from __future__ import annotations

import math

from .. import svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from . import _dist_common as dc

META = {
    "slug": "connected-scatter",
    "name": "Connected scatter plot",
    "family": "correlation",
    "encoding": "position × position, ordered by a connecting path",
    "best_for": "How two measures moved together over time: did one lead, lag, or decouple from the other",
    "read": "Each dot is one period, placed by its two values; the line joins periods in time order and the small "
            "arrows show direction. Horizontal runs mean only x changed; vertical runs mean only y changed.",
    "why": "Two line charts make the reader line up dates by eye; one path shows the joint movement directly, so "
           "a lag or a break in the relationship is a visible turn in the path.",
    "watch": "Unfamiliar to many readers: label the start and end and say how to read it. A path that crosses "
             "itself many times becomes a tangle; past ~25 points, use two aligned line charts.",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 3)
    xs, ys = dc.nums(ctx, "x"), dc.nums(ctx, "y")
    order = dc.strs(ctx, "order")
    if len(set(order)) != len(order):
        dup = next(o for o in order if order.count(o) > 1)
        raise SpecError(f"connected-scatter: `encoding.order` value {dup!r} repeats; each row is one period")
    if len(xs) > 40:
        raise SpecError(f"connected-scatter: {len(xs)} points tangle; keep ≤40 or use two aligned line charts")
    dc.check_focus(ctx, order, "period (a value of encoding.order)")
    every = int(dc.opt_num(ctx, "label_every", 0, lo=0, hi=100) or 0)
    plot, x, y = dc.xy_frame(ctx, xs, ys, pad=0.08, x_title=ctx.opt.get("x_title"),
                             y_title_s=ctx.opt.get("y_title"),
                             x_zero=bool(ctx.opt.get("x_zero")), y_zero=bool(ctx.opt.get("y_zero")))
    dc.coord_anchors(ctx, x, y)
    pts = [(x(a), y(b)) for a, b in zip(xs, ys)]
    placer = dc.Placer(plot)
    placer.block_path(pts, every=5, r=1.5)
    ctx.add(svg.el("path", d=svg.path_d(pts), fill="none", stroke=ctx.c("muted"), stroke_width=1.75,
                   stroke_linejoin="round"))
    # direction chevrons at segment midpoints (skip segments too short to hold one)
    heads = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        if L < 22:
            continue
        ux, uy = (xb - xa) / L, (yb - ya) / L
        mx, my = (xa + xb) / 2 + ux * 3, (ya + yb) / 2 + uy * 3
        tri = [(mx, my), (mx - ux * 7 - uy * 3.5, my - uy * 7 + ux * 3.5), (mx - ux * 7 + uy * 3.5, my - uy * 7 - ux * 3.5)]
        heads.append(svg.el("path", d=svg.path_d(tri, close=True), fill=ctx.c("muted")))
    ctx.add(svg.g(heads))
    last = len(pts) - 1
    for i, ((px, py), o, a, b) in enumerate(zip(pts, order, xs, ys)):
        focal = ctx.is_focus(o) or (i == last and not ctx.focus)
        ctx.add(svg.el("circle", svg.title(f"{o}: {dc.fmt(ctx, a, 'x')}, {dc.fmt(ctx, b, 'y')}"), cx=float(px),
                       cy=float(py), r=5.0 if focal or i == last else 3.5,
                       fill=ctx.c("accent") if focal else ctx.c("muted") if i else ctx.c("paper"),
                       stroke=ctx.c("accent") if focal else ctx.c("muted"), stroke_width=1.5))
        placer.block_point(px, py, 5)
        ctx.anchor(o, px, py)
    # labels: start, end and focal periods always; others every `label_every` where they fit
    must = {0, last} | {i for i, o in enumerate(order) if ctx.is_focus(o)}
    for i in sorted(must, key=lambda i: (i not in (0, last), i)):
        o, (px, py) = order[i], pts[i]
        role = "accent" if ctx.is_focus(o) or (i == last and not ctx.focus) else "ink"
        anchor, tx, ty = placer.place(px, py, o, size=FONT_LABEL, r=5, force=True)
        ctx.add_overlay(ctx.label(tx, ty, o, size=FONT_LABEL, role=role, anchor=anchor))
    if every:
        for i in range(0, len(pts), every):
            if i in must:
                continue
            got = placer.place(*pts[i], order[i], size=FONT_VALUE, family="mono", weight=400, r=4)
            if got:
                anchor, tx, ty = got
                ctx.add_overlay(ctx.mono(tx, ty, order[i], size=FONT_VALUE, role="muted", anchor=anchor))
