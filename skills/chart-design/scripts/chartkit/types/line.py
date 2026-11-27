"""Line chart: one series over continuous time. Position encodes value."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_VALUE, SpecError
from ..scales import Linear, Time, parse_date

META = {
    "slug": "line",
    "name": "Line chart",
    "family": "evolution",
    "encoding": "position",
    "best_for": "One numeric series changing over continuous time",
    "read": "Time runs left to right; height is the value. The slope between points is the rate of change.",
    "why": "Position on a common scale is the most precise encoding, and the connecting line makes trend and rate of change visible at a glance.",
    "watch": "A line axis may start above zero, but the floor must be visible and stated. Don't connect points across gaps in the data; break the line.",
}


def render(ctx) -> None:
    xs = ctx.values("x", cast=str)
    ys = [None if v is None else float(v) for v in ctx.values("y", cast=None)]
    if len(xs) < 2:
        raise SpecError("line: needs at least two points")
    pts = sorted(zip(xs, ys), key=lambda p: parse_date(p[0]))
    present = [v for _, v in pts if v is not None]
    zero = ctx.opt.get("zero", True)
    y_scale_domain = [min(present), max(present)]
    end_label = ctx.opt.get("series_label", "")
    right = 24 + max(ctx.label_width([end_label]) if end_label else 0, 48)
    plot = ctx.plot_rect(left=64, right=right, top=28, bottom=32)
    y = Linear(y_scale_domain, [plot.y1, plot.y], zero=zero)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - right
    x = Time([p[0] for p in pts], [plot.x, plot.x1])
    ctx.svg_attrs["baseline-zero"] = "true" if y.includes_zero else "false"
    axes.y_linear(ctx, y, plot, title=ctx.opt.get("value_title"))
    axes.x_time(ctx, x, plot)
    if not y.includes_zero:
        ctx.add(ctx.mono(plot.x - 8, plot.y1 + 18, "axis floor ≠ 0", size=9, role="soft", anchor="end"))

    color = ctx.c("accent") if ctx.opt.get("focal", True) else ctx.c("muted")
    segments, cur = [], []
    for d, v in pts:
        if v is None:
            if cur:
                segments.append(cur)
            cur = []
            continue
        cur.append((x(d), y(v)))
    if cur:
        segments.append(cur)
    for seg in segments:
        ctx.add(svg.el("path", d=svg.path_d(seg), fill="none", stroke=color, stroke_width=2.5,
                       stroke_linejoin="round", stroke_linecap="round"))
    for d, v in pts:
        if v is None:
            continue
        ctx.add(svg.el("circle", svg.title(f"{d}: {ctx.fmt(v)}"), cx=float(x(d)), cy=float(y(v)), r=2.5,
                       fill=color, data_v=f"{v:g}"))
        ctx.anchor(d, x(d), y(v))
    last_d, last_v = next((d, v) for d, v in reversed(pts) if v is not None)
    ctx.add_overlay(ctx.mono(x(last_d) + 8, y(last_v) + 4, ctx.fmt(last_v), size=FONT_VALUE, role="accent",
                             weight=500))
    if ctx.opt.get("series_label"):
        ctx.add_overlay(ctx.label(x(last_d) + 8, y(last_v) - 10, ctx.opt["series_label"], size=12, role="accent"))
    for d, v in pts:
        if v is None:
            ctx.add(ctx.mono(x(d), plot.y1 - 6, "no data", size=9, role="soft", anchor="middle"))
