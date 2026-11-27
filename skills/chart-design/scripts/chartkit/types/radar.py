"""Radar (spider): 1-4 profiles across 3-10 attributes that share one 0-based scale."""
from __future__ import annotations

import math

from .. import svg
from ..ctx import FONT_LABEL, SpecError
from ..scales import Linear
from ._cat_common import halo, polar, rows_or_raise, sans_w, side_anchor, wide_columns

META = {
    "slug": "radar",
    "name": "Radar chart",
    "family": "ranking",
    "encoding": "position along radial axes (polygon area is incidental)",
    "best_for": "Comparing the shape of one to three profiles across a handful of attributes on the same 0-based scale",
    "read": "Each spoke is one attribute, scored from the center (zero) outward on the same scale. Each polygon joins one profile's scores; the focal profile is filled.",
    "why": "Use it only when the audience already reads profiles this way (skills, product scorecards) and the overall shape is the message. A grouped bar or dot plot is almost always clearer.",
    "watch": "Spoke order is arbitrary and changes the polygon's shape and area; neighbouring spokes look related when they aren't. Never mix scales across spokes.",
}

MAX_SERIES = 4


def _profiles(ctx):
    data = rows_or_raise(ctx, "radar")
    name_col = ctx.field("series")
    axes_ = ctx.enc.get("axes")
    if axes_ is None:
        raise SpecError("radar: `encoding.axes` is required: list the 3-10 attribute columns (one spoke each)")
    cols, matrix = wide_columns(ctx, "radar", "axes", min_cols=3, max_cols=10)
    names = [str(r.get(name_col)) for r in data]
    if len(set(names)) != len(names):
        raise SpecError("radar: `encoding.series` values repeat; one row per profile")
    if len(names) > MAX_SERIES:
        raise SpecError(f"radar: {len(names)} profiles; past {MAX_SERIES} the polygons are unreadable. "
                        "Use a parallel-coordinates chart or small multiples of bars")
    if any(v < 0 for col in matrix for v in col):
        raise SpecError("radar: negative scores; spokes start at zero in the center. Use a dot plot or grouped bar")
    profiles = {n: [matrix[j][i] for j in range(len(cols))] for i, n in enumerate(names)}
    return cols, profiles


def render(ctx) -> None:
    cols, profiles = _profiles(ctx)
    names = list(profiles)
    vmax = float(ctx.opt.get("max", max(max(p) for p in profiles.values())))
    if vmax <= 0:
        raise SpecError("radar: options.max must be positive")
    n = len(cols)
    lab_w = max(sans_w(c, FONT_LABEL) for c in cols)
    top, bottom = 30, ctx.bottom_reserved() + 18
    avail_h = ctx.H - top - bottom
    R = min(avail_h / 2 - 18, ctx.W / 2 - lab_w - 60)
    cx, cy = ctx.W / 2, top + avail_h / 2
    if ctx.spec.get("annotations"):
        cx = 24 + lab_w + 30 + R
    scale = Linear([0, vmax], [0, R], zero=True, count=4)
    R = scale(scale.d1)
    ang = [i * 2 * math.pi / n for i in range(n)]

    for t in scale.ticks():
        if t == 0:
            continue
        pts = [polar(cx, cy, scale(t), a) for a in ang]
        ctx.add(svg.el("path", d=svg.path_d(pts, close=True), fill="none", stroke=ctx.c("rule"), stroke_width=1))
        # tick labels sit on the grid edge between the last spoke and the first, clear of the vertices
        tx, ty = polar(cx, cy, scale(t) * math.cos(math.pi / n), -math.pi / n)
        ctx.add_overlay(halo(ctx, tx - 3, ty + 3, ctx.fmt(t), size=10, role="soft", anchor="end", weight=400,
                             family="mono"))
    for a, c in zip(ang, cols):
        ex, ey = polar(cx, cy, R, a)
        ctx.add(svg.el("line", x1=float(cx), y1=float(cy), x2=float(ex), y2=float(ey), stroke=ctx.c("rule-solid"),
                       stroke_width=1))
        lx, ly = polar(cx, cy, R + 14, a)
        anchor = side_anchor(a)
        ly += 4 + (-6 if math.cos(a) > 0.9 else 8 if math.cos(a) < -0.9 else 0)
        ctx.add_overlay(ctx.label(lx, ly, c, anchor=anchor, role="ink"))
        ctx.anchor(c, lx, ly - 4)

    focus = [s for s in names if ctx.is_focus(s)]
    order = [s for s in names if s not in focus] + focus  # focal profile drawn last, on top

    def color(s):
        if focus:
            return ctx.c("accent") if s in focus else ctx.c("muted")
        return ctx.series(names.index(s)) if len(names) > 1 else ctx.c("accent")

    for s in order:
        vals = profiles[s]
        pts = [polar(cx, cy, scale(v), a) for v, a in zip(vals, ang)]
        focal = s in focus or (not focus and len(names) == 1)
        ctx.add(svg.el("path", d=svg.path_d(pts, close=True),
                       fill=ctx.alpha("accent", 0.14) if focal else "none",
                       stroke=color(s), stroke_width=2.5 if focal else 1.75, stroke_linejoin="round"))
        for (px, py), v, c in zip(pts, vals, cols):
            ctx.add(svg.el("circle", svg.title(f"{s} · {c}: {v:g}"), cx=float(px), cy=float(py), r=3.5 if focal else 3.0,
                           fill=color(s), stroke=ctx.c("paper"), stroke_width=1))
            ctx.anchor(f"{s}|{c}", px, py)
    _series_labels(ctx, names, profiles, cols, ang, scale, cx, cy, color)


def _series_labels(ctx, names, profiles, cols, ang, scale, cx, cy, color) -> None:
    """Label each profile on the spoke where it stands furthest from the others.

    A leading profile is labelled in the gap between it and the next polygon inward (or just
    outside its vertex when that gap is tight); a profile that trails everywhere is labelled inside
    its own vertex.
    """
    for s in names:
        mine = profiles[s]
        others = [profiles[o] for o in names if o != s]
        if not others:
            i = max(range(len(cols)), key=lambda j: mine[j])
            r = scale(mine[i]) / 2
        else:
            margins = [mine[j] - max(o[j] for o in others) for j in range(len(cols))]
            i = max(range(len(cols)), key=lambda j: margins[j])
            if margins[i] > 0:
                gap_px = scale(mine[i]) - scale(max(o[i] for o in others))
                r = scale(mine[i]) - gap_px / 2 if gap_px >= 30 else scale(mine[i]) + 16
            else:
                inner = [min(o[j] for o in others) - mine[j] for j in range(len(cols))]
                i = max(range(len(cols)), key=lambda j: -inner[j])
                r = scale(mine[i]) - 16
        lx, ly = polar(cx, cy, r, ang[i])
        ctx.add_overlay(halo(ctx, lx, ly + 4, s, role=color(s), anchor="middle"))
        ctx.anchor(s, lx, ly)
