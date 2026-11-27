"""Multi-line chart: several series over continuous time on one shared value scale."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_LABEL, SpecError
from . import _evo_common as evo

META = {
    "slug": "multi-line",
    "name": "Multi-line chart",
    "family": "evolution",
    "encoding": "position",
    "best_for": "Comparing how two to five series change over the same period",
    "read": "Time runs left to right; height is the value, on one scale shared by every line. Each line is named at its right end, so no legend is needed.",
    "why": "Position on a common scale is the most precise encoding, so lines can be compared at any date. Accenting one series and muting the rest tells the reader where to look.",
    "watch": "Past five lines the chart becomes spaghetti: accent one or two and mute the rest, or split into small multiples. Never connect across missing values.",
}


def render(ctx) -> None:
    dates, keys, table = evo.long_series(ctx)
    if len(keys) < 2:
        raise SpecError("multi-line: only one series in encoding.series; use type `line` for a single series")
    colors = evo.palette_or_muted(ctx, keys)
    present = [v for k in keys for v in table[k].values() if v is not None]
    if not present:
        raise SpecError("multi-line: every value is null")
    zero = ctx.opt.get("zero", True)

    last = {}
    for k in keys:
        d = next((d for d in reversed(dates) if table[k][d] is not None), None)
        if d is None:
            raise SpecError(f"multi-line: series {k!r} has no values")
        last[k] = d
    lab_w = max(evo.label_width(ctx, k) + 6 + evo.value_width(ctx, ctx.fmt(table[k][last[k]])) for k in keys)
    right = 24 + 10 + lab_w
    plot, y = evo.time_frame(ctx, [min(present), max(present)], right, zero=zero)
    x = evo.make_time(dates, plot)
    ctx.svg_attrs["baseline-zero"] = "true" if y.includes_zero else "false"
    axes.y_linear(ctx, y, plot)
    evo.y_title(ctx, plot, ctx.opt.get("value_title"))
    axes.x_time(ctx, x, plot)
    if not y.includes_zero:
        ctx.add(ctx.mono(plot.x - 8, plot.y1 + 18, "axis floor ≠ 0", size=9, role="soft", anchor="end"))

    focal_mode = bool(ctx.focus)
    order = sorted(keys, key=lambda k: ctx.is_focus(k))  # focal lines drawn last, on top
    for k in order:
        col = colors[k]
        width = 2.5 if ctx.is_focus(k) else (1.75 if focal_mode else 2)
        for run in evo.runs([(x(d), None if table[k][d] is None else y(table[k][d])) for d in dates]):
            if len(run) == 1:
                ctx.add(svg.el("circle", cx=float(run[0][0]), cy=float(run[0][1]), r=2, fill=col))
            else:
                ctx.add(svg.el("path", d=svg.path_d(run), fill="none", stroke=col, stroke_width=width,
                               stroke_linejoin="round", stroke_linecap="round", class_="series"))
        show_dots = ctx.is_focus(k)
        for d in dates:
            v = table[k][d]
            if v is None:
                continue
            ctx.add(svg.el("circle", svg.title(f"{k} · {d}: {v:,.10g}"), cx=float(x(d)), cy=float(y(v)),
                           r=2.5 if show_dots else 3.5, fill=col, fill_opacity=None if show_dots else 0,
                           data_v=f"{v:g}"))
            ctx.anchor(f"{k}:{d}", x(d), y(v))
        ctx.anchor(k, x(last[k]), y(table[k][last[k]]))

    # end labels: name + last value, stacked so they never overlap
    want = [y(table[k][last[k]]) + 4 for k in keys]
    got = evo.spread(want, FONT_LABEL + 3, plot.y + 8, plot.y1 + 4)
    lx = plot.x1 + 10
    for k, w, g in zip(keys, want, got):
        role = colors[k]
        ex, ey = x(last[k]), y(table[k][last[k]])
        if abs(g - w) > 2 or ex < plot.x1 - 1:
            ctx.add(svg.el("line", x1=float(ex + 3), y1=float(ey), x2=float(lx - 3), y2=float(g - 4),
                           stroke=ctx.c("rule-solid"), stroke_width=1))
        ctx.add_overlay(evo.name_value(ctx, lx, g, k, ctx.fmt(table[k][last[k]]), role))
    for d in dates:
        if all(table[k][d] is None for k in keys):
            ctx.add(ctx.mono(x(d), plot.y1 - 6, "no data", size=9, role="soft", anchor="middle"))
