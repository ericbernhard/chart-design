"""Hexbin: many (x, y) points counted into hexagonal cells; cell color = how many fell in it."""
from __future__ import annotations

from .. import stats, svg
from ..ctx import SpecError
from . import _dist_common as dc

META = {
    "slug": "hexbin",
    "name": "Hexbin plot",
    "family": "correlation",
    "encoding": "position × position + color (count per cell, sequential)",
    "best_for": "Two numeric variables with too many points for a scatter (a few hundred to millions)",
    "read": "The plane is tiled with equal hexagons; each is shaded by how many observations fall inside it, "
            "darker meaning more. Empty space had no observations.",
    "why": "Counting into cells shows where the mass of the data sits, which a scatter of hundreds of overlapping "
           "dots hides, while keeping both axes as precise positions.",
    "watch": "Cell size changes the picture as bin width does in a histogram. Color is the least precise channel: "
             "read concentration, not exact counts (tooltips carry those).",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 20)
    xs, ys = dc.nums(ctx, "x"), dc.nums(ctx, "y")
    dc.check_focus(ctx, ["peak"], "cell (hexbin's focal key is \"peak\", the densest cell)")
    radius = dc.opt_num(ctx, "radius", 12, lo=4, hi=60)
    plot, x, y = dc.xy_frame(ctx, xs, ys, top=56, x_title=ctx.opt.get("x_title"), y_title_s=ctx.opt.get("y_title"))
    dc.coord_anchors(ctx, x, y)
    bins = stats.hexbin([(x(a), y(b)) for a, b in zip(xs, ys)], radius)
    if len(bins) < 3:
        raise SpecError(f"hexbin: only {len(bins)} cells; lower `options.radius` (now {radius:g}px)")
    cmax = max(b["count"] for b in bins)
    steps = 6

    def shade(c: int) -> str:
        t = 0 if cmax == 1 else (c - 1) / (cmax - 1)
        return ctx.seq(0.18 + 0.82 * t)

    clip = ctx.uid("clip")
    ctx.add(svg.el("clipPath", svg.el("rect", x=float(plot.x), y=float(plot.y), width=float(plot.w),
                                      height=float(plot.h)), id=clip))
    cells = []
    peak = max(bins, key=lambda b: b["count"])
    for b in sorted(bins, key=lambda b: b["count"]):
        tip = (f"{b['count']} point{'s' if b['count'] != 1 else ''} around "
               f"{dc.fmt(ctx, x.invert(b['x']), 'x')}, {dc.fmt(ctx, y.invert(b['y']), 'y')}")
        cells.append(svg.el("path", svg.title(tip), d=stats.hexagon_path(b["x"], b["y"], radius),
                            fill=shade(b["count"]), stroke=ctx.c("paper"), stroke_width=0.75))
    ctx.add(svg.g(cells, clip_path=f"url(#{clip})"))
    if ctx.is_focus("peak"):
        ctx.add(svg.el("path", svg.title(f"Densest cell: {peak['count']} points"),
                       d=stats.hexagon_path(peak["x"], peak["y"], radius), fill="none", stroke=ctx.c("accent"),
                       stroke_width=2.25))
    ctx.anchor("peak", peak["x"], peak["y"])
    if ctx.opt.get("show_points"):
        ctx.add(svg.g([svg.el("circle", cx=float(x(a)), cy=float(y(b)), r=1.2, fill=ctx.c("ink"), fill_opacity=0.5)
                       for a, b in zip(xs, ys)]))
    ramp = [shade(round(1 + (cmax - 1) * i / (steps - 1))) for i in range(steps)]
    dc.ramp_key(ctx, plot.x1, plot.y - 38, ctx.opt.get("key_title", "Points per cell"), "1", f"{cmax:,}", ramp)
