"""Grouped bar: two categoric dimensions, bars side by side within each category, length from zero."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_LABEL, FONT_VALUE
from ..scales import Band, Linear
from ._cat_bars import series_color, sort_categories, table
from ._cat_common import mono_w, sans_w

META = {
    "slug": "grouped-bar",
    "name": "Grouped bar chart",
    "family": "ranking",
    "encoding": "length on a common zero baseline",
    "best_for": "Comparing two or three sub-groups side by side within each category (this year vs last, plan A vs B)",
    "read": "Each cluster is one category; within it, each bar is one series, in the same order and color every time. Compare bars inside a cluster, or follow one color across clusters.",
    "why": "Every bar sits on the same zero baseline, so both within-cluster and across-cluster comparisons stay accurate (length, Cleveland rank 3).",
    "watch": "Past three bars per cluster the eye stops comparing; use small multiples. If the total per category is the message, use a stacked bar.",
}


def render(ctx) -> None:
    cats, series, cells = table(ctx, "grouped-bar")
    key_series = ctx.opt.get("sort_by", next((s for s in series if ctx.is_focus(s)), series[-1]))
    cats = sort_categories(ctx, "grouped-bar", cats, lambda c: cells.get((c, key_series), float("-inf")))
    color = series_color(ctx, series)
    vals = list(cells.values())
    vmin, vmax = min(0, *vals), max(0, *vals)
    ctx.svg_attrs["baseline-zero"] = "true"
    horizontal = ctx.opt.get("orientation", "horizontal" if len(cats) > 6 else "vertical") == "horizontal"
    if horizontal:
        _horizontal(ctx, cats, series, cells, color, vmin, vmax)
    else:
        _vertical(ctx, cats, series, cells, color, vmin, vmax)


def _vertical_layout(ctx, cats, series, vmin, vmax):
    plot = ctx.plot_rect(left=64, right=24, top=52, bottom=36)
    y = Linear([vmin, vmax], [plot.y1, plot.y], zero=True)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - 24
    outer = Band(cats, [plot.x, plot.x1], padding_inner=0.28, padding_outer=0.12)
    inner = Band(series, [0, outer.bandwidth], padding_inner=0.08, padding_outer=0)
    return plot, y, outer, inner


def _vertical(ctx, cats, series, cells, color, vmin, vmax) -> None:
    plot, y, outer, inner = _vertical_layout(ctx, cats, series, vmin, vmax)
    # series names over the first cluster when they fit, else a legend; a legend needs its
    # band reserved before layout, so register it and lay out again
    direct = all(sans_w(s, FONT_LABEL - 1) <= inner.step + 2 for s in series)
    if not direct:
        for s in series:
            ctx.legend(s, color(s))
        plot, y, outer, inner = _vertical_layout(ctx, cats, series, vmin, vmax)
    axes.y_linear(ctx, y, plot)
    if ctx.opt.get("value_title"):  # left-aligned: axes.y_linear's right-anchored title overruns a narrow gutter
        axes.axis_title(ctx, ctx.opt["value_title"], 24, plot.y - 36)
    axes.x_band(ctx, outer, plot)
    y0 = y(0)
    fits = inner.bandwidth >= max(mono_w(ctx.fmt(v), FONT_VALUE - 1) for v in cells.values()) + 2
    for c in cats:
        for s in series:
            if (c, s) not in cells:
                continue
            v = cells[(c, s)]
            x, y1 = outer(c) + inner(s), y(v)
            ctx.add(svg.el("rect", svg.title(f"{c} · {s}: {v:g}"), x=float(x), y=float(min(y0, y1)),
                           width=float(inner.bandwidth), height=float(abs(y1 - y0)), fill=color(s),
                           **ctx.len_attrs(v, "value", "y")))
            if fits:
                ty = y1 - 6 if v >= 0 else y1 + 14
                ctx.add_overlay(ctx.mono(x + inner.bandwidth / 2, ty, ctx.fmt(v), size=FONT_VALUE - 1,
                                         role="accent" if ctx.is_focus(s) else "muted", anchor="middle", weight=500))
            ctx.anchor(f"{c}|{s}", x + inner.bandwidth / 2, y1 - 25 if v >= 0 else y1 + 25)
        top = min(y(cells[(c, s)]) for s in series if (c, s) in cells)
        ctx.anchor(c, outer.center(c), top - 20)
    axes.baseline(ctx, plot, y=y0)
    first = cats[0]
    if direct:
        for s in series:
            cx = outer(first) + inner(s) + inner.bandwidth / 2
            ctx.add_overlay(ctx.label(cx, plot.y - 16, s, size=FONT_LABEL - 1, role=color(s), anchor="middle"))
            ctx.add(svg.el("line", x1=float(cx), x2=float(cx), y1=float(plot.y - 12), y2=float(plot.y - 4),
                           stroke=ctx.c("rule-solid"), stroke_width=1))


def _horizontal(ctx, cats, series, cells, color, vmin, vmax) -> None:
    left = 24 + ctx.label_width(cats) + 14
    tail = max(mono_w(ctx.fmt(v), FONT_VALUE) for v in cells.values()) + 8 + max(sans_w(s, FONT_LABEL - 1) for s in series)
    plot = ctx.plot_rect(left=left, right=24 + tail, top=20, bottom=36)
    x = Linear([vmin, vmax], [plot.x, plot.x1], zero=True)
    outer = Band(cats, [plot.y, plot.y1], padding_inner=0.3, padding_outer=0.1)
    inner = Band(series, [0, outer.bandwidth], padding_inner=0.1, padding_outer=0)
    axes.x_linear(ctx, x, plot, title=ctx.opt.get("value_title"))
    axes.y_band(ctx, outer, plot)
    x0 = x(0)
    for ci, c in enumerate(cats):
        for s in series:
            if (c, s) not in cells:
                continue
            v = cells[(c, s)]
            x1, yy = x(v), outer(c) + inner(s)
            ctx.add(svg.el("rect", svg.title(f"{c} · {s}: {v:g}"), x=float(min(x0, x1)), y=float(yy),
                           width=float(abs(x1 - x0)), height=float(inner.bandwidth), fill=color(s),
                           **ctx.len_attrs(v, "value", "x")))
            lab = ctx.fmt(v)
            ty = yy + inner.bandwidth / 2 + 4
            tx = x1 + (6 if v >= 0 else -6)
            ctx.add_overlay(ctx.mono(tx, ty, lab, size=FONT_VALUE, role="accent" if ctx.is_focus(s) else "muted",
                                     anchor="start" if v >= 0 else "end", weight=500))
            end = tx + mono_w(lab, FONT_VALUE) + 8
            if ci == 0 and v >= 0:
                ctx.add_overlay(ctx.label(end, ty, s, size=FONT_LABEL - 1, role=color(s)))
                end += sans_w(s, FONT_LABEL - 1) + 4
            ctx.anchor(f"{c}|{s}", end, ty - 4)
        ctx.anchor(c, plot.x1, outer.center(c))
    axes.baseline(ctx, plot, x=x0)
