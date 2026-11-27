"""Area chart: one series over time, filled down to a zero baseline so volume reads as area."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import SpecError
from . import _evo_common as evo

META = {
    "slug": "area",
    "name": "Area chart",
    "family": "evolution",
    "encoding": "position + area from zero",
    "best_for": "One quantity over time where the volume or running total is the message",
    "read": "Time runs left to right; the top edge is the value and the filled height down to zero is the amount. Read the edge for change, the fill for size.",
    "why": "The fill turns a line into a quantity: storage held, backlog open, people enrolled. Filling down to zero makes the height a length, so the area is honest only on a zero baseline.",
    "watch": "The value axis must start at zero (a filled height IS a length). For several series that must be compared, use a multi-line chart; a stack hides every band but the bottom one.",
}


def render(ctx) -> None:
    if ctx.opt.get("zero", True) is False:
        raise SpecError("area: options.zero = false is not allowed; a filled area is a length from zero. "
                        "Use type `line` with zero: false to show change on a raised floor")
    if ctx.enc.get("series"):
        raise SpecError("area: encoding.series is set; one series only. Use `stacked-area` for a total "
                        "made of parts, or `multi-line` to compare series")
    dates, _keys, table = evo.long_series(ctx, need_series=False)
    vals = table["value"]
    present = [v for v in vals.values() if v is not None]
    if not present:
        raise SpecError("area: every value is null")
    label = ctx.opt.get("series_label", "")
    last_d = next(d for d in reversed(dates) if vals[d] is not None)
    lab_w = max(evo.label_width(ctx, label) if label else 0, evo.value_width(ctx, ctx.fmt(vals[last_d])))
    right = 24 + 10 + max(lab_w, 40)
    plot, y = evo.time_frame(ctx, [min(present), max(present)], right, zero=True)
    x = evo.make_time(dates, plot)
    ctx.svg_attrs["baseline-zero"] = "true"
    axes.y_linear(ctx, y, plot)
    evo.y_title(ctx, plot, ctx.opt.get("value_title"))
    axes.x_time(ctx, x, plot)

    focal = ctx.opt.get("focal", True)
    role = "accent" if focal else "series-1"
    edge = ctx.c(role)
    fill = ctx.alpha(role, 0.28 if focal else 0.22)
    y0 = y(0)
    for run in evo.runs([(x(d), vals[d]) for d in dates]):
        top = [(px, y(v)) for px, v in run]
        poly = top + [(top[-1][0], y0), (top[0][0], y0)]
        ctx.add(svg.el("path", d=svg.path_d(poly, close=True), fill=fill, stroke="none", class_="area"))
        if len(top) > 1:
            ctx.add(svg.el("path", d=svg.path_d(top), fill="none", stroke=edge, stroke_width=2,
                           stroke_linejoin="round", stroke_linecap="round"))
    axes.baseline(ctx, plot, y=y0)
    for d in dates:
        v = vals[d]
        if v is None:
            ctx.add(ctx.mono(x(d), plot.y1 - 6, "no data", size=9, role="soft", anchor="middle"))
            continue
        ctx.add(svg.el("circle", svg.title(f"{d}: {v:,.10g}"), cx=float(x(d)), cy=float(y(v)), r=4,
                       fill=edge, fill_opacity=0, data_v=f"{v:g}"))
        ctx.anchor(d, x(d), y(v))
    lx, ly = x(last_d) + 8, y(vals[last_d])
    ctx.add(svg.el("circle", cx=float(x(last_d)), cy=float(ly), r=3, fill=edge))
    ctx.add_overlay(ctx.mono(lx, ly + 4, ctx.fmt(vals[last_d]), role=role, weight=500))
    if label:
        ctx.add_overlay(ctx.label(lx, ly - 10, label, role=role))
