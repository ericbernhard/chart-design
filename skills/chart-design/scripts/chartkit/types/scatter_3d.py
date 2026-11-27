"""3-D scatter: a static oblique (cabinet) projection with a floor grid and drop lines for depth.

The skill's rule is to avoid 3-D charts (decision-tree.md §4); this exists for the rare case where the
reader needs all three axes in one view. Two 2-D scatters or a bubble chart usually serve better.
"""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, FONT_TICK, SpecError
from ..scales import Linear
from . import _dist_common as dc

META = {
    "slug": "scatter-3d",
    "name": "3-D scatter plot",
    "family": "correlation",
    "encoding": "position × position × projected depth",
    "best_for": "Rarely: three numeric variables whose joint shape (an interaction) is the point, for a technical audience",
    "read": "Each dot hangs above the floor at its height (third value); the dashed drop line lands on the floor "
            "at its two other values, read against the floor grid. The floor recedes up and to the right.",
    "why": "When the story is an interaction (high only where both inputs are high), one projected view can show "
           "the corner where it happens. The drop lines and floor grid restore the depth a flat page loses.",
    "watch": "Depth is ambiguous on a static page: a dot can sit high, or far back. Prefer small multiples of "
             "2-D scatters or a bubble chart; use this only for a technical audience, with drop lines on.",
    "size": "doc-tall",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 3)
    xs, ys, zs = dc.nums(ctx, "x"), dc.nums(ctx, "y"), dc.nums(ctx, "z")
    if len(xs) > 200:
        raise SpecError(f"scatter-3d: {len(xs)} points; a static 3-D view cannot separate that many. "
                        "Use a hexbin of two variables, or small multiples")
    labels = dc.strs(ctx, "label") if ctx.enc.get("label") else [None] * len(xs)
    dc.check_focus(ctx, [l for l in labels if l], "point label")
    angle = math.radians(dc.opt_num(ctx, "angle", 30, lo=15, hi=60))
    plot = ctx.plot_rect(left=64, right=40, top=40, bottom=56)

    def norm(vals, axis):
        lo_clip = 0.0 if min(vals) >= 0 else None
        return Linear(dc.padded(vals, 0.05, lo_clip), [0, 1], count=5)

    sx, sy, sz = norm(xs, "x"), norm(ys, "y"), norm(zs, "z")
    fz = dc.fkey(ctx, "z")
    zw = max(textlib.width(ctx.fmt(t, fz), FONT_TICK, "mono") for t in sz.ticks())
    yw = max(textlib.width(ctx.fmt(t, dc.fkey(ctx, "y")), FONT_TICK, "mono") for t in sy.ticks())
    ox = 24 + zw + 14
    # cabinet proportions: the receding axis is drawn at ~half the front width
    k = dc.opt_num(ctx, "depth", 0.55, lo=0.3, hi=1.0)
    wf = (ctx.W - 40 - yw - 14 - ox) / (1 + k * math.cos(angle))
    depth = k * wf
    if depth * math.sin(angle) > plot.h * 0.45:  # keep the front face at least 55% of the height
        depth = plot.h * 0.45 / math.sin(angle)
    ddx, ddy = depth * math.cos(angle), depth * math.sin(angle)
    wf = ctx.W - 40 - yw - 14 - ddx - ox
    hf = plot.h - ddy
    oy = plot.y1

    def P(u, v, w):
        return ox + u * wf + v * ddx, oy - w * hf - v * ddy

    def line(a, b, **kw):
        return svg.el("line", x1=float(a[0]), y1=float(a[1]), x2=float(b[0]), y2=float(b[1]), **kw)

    grid, rule, solid = [], ctx.c("rule"), ctx.c("rule-solid")
    for t in sx.ticks():  # floor and back wall verticals at x ticks
        u = sx(t)
        grid.append(line(P(u, 0, 0), P(u, 1, 0), stroke=rule, stroke_width=1))
        grid.append(line(P(u, 1, 0), P(u, 1, 1), stroke=rule, stroke_width=1))
    for t in sy.ticks():  # floor and left wall at y (depth) ticks
        v = sy(t)
        grid.append(line(P(0, v, 0), P(1, v, 0), stroke=rule, stroke_width=1))
        grid.append(line(P(0, v, 0), P(0, v, 1), stroke=rule, stroke_width=1))
    for t in sz.ticks():  # height gridlines on both walls
        w = sz(t)
        grid.append(line(P(0, 0, w), P(0, 1, w), stroke=rule, stroke_width=1))
        grid.append(line(P(0, 1, w), P(1, 1, w), stroke=rule, stroke_width=1))
    floor = [P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0)]
    grid.append(svg.el("path", d=svg.path_d(floor, close=True), fill="none", stroke=solid, stroke_width=1))
    grid.append(line(P(0, 0, 0), P(0, 0, 1), stroke=solid, stroke_width=1))
    grid.append(line(P(0, 1, 0), P(0, 1, 1), stroke=solid, stroke_width=1))
    grid.append(line(P(1, 1, 0), P(1, 1, 1), stroke=solid, stroke_width=1))
    ctx.add(svg.g(grid, class_="axis axis-3d"))

    ticks = []
    for t in sx.ticks():
        px, py = P(sx(t), 0, 0)
        ticks.append(ctx.mono(px, py + 18, dc.fmt(ctx, t, "x"), anchor="middle"))
    for t in sy.ticks():
        px, py = P(1, sy(t), 0)
        ticks.append(ctx.mono(px + 8, py + 4, dc.fmt(ctx, t, "y")))
    for t in sz.ticks():
        px, py = P(0, 0, sz(t))
        ticks.append(ctx.mono(px - 8, py + 4, ctx.fmt(t, fz), anchor="end"))
    ctx.add(svg.g(ticks, class_="axis"))
    _axis_titles(ctx, P, yw)

    placer = dc.Placer(dc.Rect(ox, plot.y - 24, ctx.W - 24 - ox, plot.h + 24))
    pts = []
    for a, b, c, lab in zip(xs, ys, zs, labels):
        u, v, w = sx(a), sy(b), sz(c)
        pts.append((v, P(u, v, w), P(u, v, 0), lab, a, b, c))
    marks = []
    for v, top, foot, lab, a, b, c in sorted(pts, key=lambda p: -p[0]):  # far points first
        focal = ctx.is_focus(lab)
        role = "accent" if focal else "muted"
        marks.append(line(top, foot, stroke=ctx.alpha(role, 0.7 if focal else 0.45), stroke_width=1,
                          stroke_dasharray="2,2"))
        marks.append(svg.el("circle", cx=float(foot[0]), cy=float(foot[1]), r=1.8, fill=ctx.c(role),
                            fill_opacity=0.6))
        name = f"{lab}: " if lab else ""
        marks.append(svg.el("circle", svg.title(f"{name}{dc.fmt(ctx, a, 'x')}, {dc.fmt(ctx, b, 'y')}, "
                                                f"{ctx.fmt(c, fz)}"),
                            cx=float(top[0]), cy=float(top[1]), r=6.0 if focal else 4.5, fill=ctx.c(role),
                            stroke=ctx.c("paper"), stroke_width=1))
        placer.block_point(*top, 5)
        placer.block_path([top, foot], every=6, r=1)
        if lab:
            ctx.anchor(lab, *top)
    ctx.add(svg.g(marks))
    for v, top, foot, lab, a, b, c in pts:
        if lab and ctx.is_focus(lab):
            anchor, tx, ty = placer.place(*top, lab, size=FONT_LABEL, r=6, force=True)
            ctx.add_overlay(ctx.label(tx, ty, lab, size=FONT_LABEL, role="accent", anchor=anchor))


def _axis_titles(ctx, P, yw) -> None:
    def title(s, x, y, anchor):
        if s:
            ctx.add(ctx.label(x, y, str(s).upper(), size=FONT_AXIS_TITLE, role="soft", anchor=anchor, weight=500,
                              family="mono", letter_spacing="0.12em"))
    fx, fy = P(1, 0, 0)
    title(ctx.opt.get("x_title") or ctx.field("x"), fx, fy + 38, "end")
    bx, by = P(1, 1, 0)
    ytitle = ctx.opt.get("y_title") or ctx.field("y")
    w = textlib.width(str(ytitle).upper(), FONT_AXIS_TITLE, "mono", tracking=0.12)
    title(ytitle, min(bx + 8, ctx.W - 24 - w), by - 14, "start")
    zx, zy = P(0, 0, 1)
    title(ctx.opt.get("z_title") or ctx.field("z"), 24, zy - 16, "start")
