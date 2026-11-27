"""Scatter plot: two numeric variables, one dot per observation, optional least-squares trend."""
from __future__ import annotations

from .. import stats, svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from . import _dist_common as dc

META = {
    "slug": "scatter",
    "name": "Scatter plot",
    "family": "correlation",
    "encoding": "position × position",
    "best_for": "Whether two numeric variables move together, and which observations break the pattern",
    "read": "Each dot is one observation, placed by its two values. A band of dots running up and to the right "
            "means the two rise together; the dashed line is the least-squares fit and r its correlation.",
    "why": "Position on two common scales is the most precise encoding there is, and it shows the relationship, "
           "its strength and its exceptions at once.",
    "watch": "Correlation is not cause; name the mechanism in an annotation only if you know it. Past a few "
             "hundred points, overplotting hides density: switch to a hexbin or 2-D density.",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 3)
    xs, ys = dc.nums(ctx, "x"), dc.nums(ctx, "y")
    labels = dc.strs(ctx, "label") if ctx.enc.get("label") else [None] * len(xs)
    groups = dc.strs(ctx, "group") if ctx.enc.get("group") else None
    gkeys = list(dict.fromkeys(groups)) if groups else []
    if len(gkeys) > 6:
        raise SpecError(f"scatter: {len(gkeys)} groups; color can tell ≤6 apart. Focus one group instead, "
                        "or split into small multiples")
    dc.check_focus(ctx, [l for l in labels if l] + gkeys, "point label or group")
    ctx_points = [str(p) for p in ctx.opt.get("label_points", [])]
    dc.check_keys(ctx, ctx_points, [l for l in labels if l], "point label", "options.label_points")
    legend = bool(gkeys) and not any(ctx.is_focus(g) for g in gkeys)
    if legend:
        for i, g in enumerate(gkeys):
            ctx.legend(g, ctx.series(i), "dot")
    plot, x, y = dc.xy_frame(ctx, xs, ys, x_title=ctx.opt.get("x_title"), y_title_s=ctx.opt.get("y_title"),
                             legend=legend)
    dc.coord_anchors(ctx, x, y)
    placer = dc.Placer(plot)
    r = dc.opt_num(ctx, "radius", 4 if len(xs) <= 150 else 3 if len(xs) <= 600 else 2, lo=1, hi=8)

    if ctx.opt.get("trend"):
        slope, icept = dc.ols(xs, ys)
        rr = stats.pearson(xs, ys)
        x0, x1 = min(xs), max(xs)
        pts = [(x(x0), y(slope * x0 + icept)), (x(x1), y(slope * x1 + icept))]
        ctx.add(svg.el("line", svg.title(f"Least-squares fit: y = {slope:.4g}·x + {icept:.4g}, r = {rr:.2f}"),
                       x1=float(pts[0][0]), y1=float(pts[0][1]), x2=float(pts[1][0]), y2=float(pts[1][1]),
                       stroke=ctx.c("link"), stroke_width=1.25, stroke_dasharray="4,3"))
        placer.block_path(pts, every=5, r=2)
        ctx.anchor("trend", *pts[1])
        trend_label = (pts[1], f"r = {rr:.2f}")
    else:
        trend_label = None

    focal, plain = [], []
    for i, (a, b, lab) in enumerate(zip(xs, ys, labels)):
        g = groups[i] if groups else None
        px, py = x(a), y(b)
        placer.block_point(px, py, r + 1)
        if lab:
            ctx.anchor(lab, px, py)
        is_f = ctx.is_focus(lab) or (g is not None and ctx.is_focus(g))
        (focal if is_f else plain).append((px, py, lab, g, a, b))
    for px, py, lab, g, a, b in plain:
        fill = ctx.series(gkeys.index(g)) if (g is not None and legend) else ctx.c("muted")
        name = " · ".join(s for s in (lab, g) if s)
        ctx.add(svg.el("circle", svg.title(f"{name + ': ' if name else ''}{dc.fmt(ctx, a, 'x')}, "
                                           f"{dc.fmt(ctx, b, 'y')}"),
                       cx=float(px), cy=float(py), r=float(r), fill=fill, fill_opacity=0.75,
                       stroke=ctx.c("paper"), stroke_width=1))
    for px, py, lab, g, a, b in focal:
        name = " · ".join(s for s in (lab, g) if s)
        ctx.add(svg.el("circle", svg.title(f"{name}: {dc.fmt(ctx, a, 'x')}, {dc.fmt(ctx, b, 'y')}"),
                       cx=float(px), cy=float(py), r=float(r + 1), fill=ctx.c("accent"), stroke=ctx.c("paper"),
                       stroke_width=1))
    # labels: focal first (always drawn), then requested context labels (drawn only where they fit)
    for px, py, lab, g, a, b in focal:
        if lab and ctx.is_focus(lab):
            anchor, tx, ty = placer.place(px, py, lab, size=FONT_LABEL, r=r + 1, force=True)
            ctx.add_overlay(ctx.label(tx, ty, lab, size=FONT_LABEL, role="accent", anchor=anchor))
    for px, py, lab, g, a, b in plain:
        if lab and lab in ctx_points:
            got = placer.place(px, py, lab, size=FONT_LABEL - 1, weight=500, r=r)
            if got:
                anchor, tx, ty = got
                ctx.add_overlay(ctx.label(tx, ty, lab, size=FONT_LABEL - 1, role="ink", anchor=anchor, weight=500))
    if trend_label:
        (tx, ty), s = trend_label
        got = placer.place(tx, ty, s, size=FONT_VALUE, family="mono", weight=500, r=2, force=True)
        anchor, lx, ly = got
        ctx.add_overlay(ctx.mono(lx, ly, s, size=FONT_VALUE, role="link", anchor=anchor, weight=500))
