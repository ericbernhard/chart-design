"""Bar chart: one value per category, length on a common zero baseline."""
from __future__ import annotations

from .. import axes, svg
from .. import text as textlib
from ..ctx import FONT_VALUE, SpecError
from ..scales import Band, Linear

META = {
    "slug": "bar",
    "name": "Bar chart",
    "family": "ranking",
    "encoding": "length",
    "best_for": "Comparing one quantity across categories, sorted by value",
    "read": "Each bar's length from the zero line is its value. Bars are sorted so rank reads top to bottom.",
    "why": "Length on a common baseline is the second most precise encoding after position (Cleveland). It is the default for one numeric across categories.",
    "watch": "The value axis must start at zero; a truncated bar axis exaggerates differences. Past ~12 categories, use a dot plot.",
}


def render(ctx) -> None:
    cats = [str(c) for c in ctx.values("x", cast=str)]
    vals = ctx.values("y")
    if not cats:
        raise SpecError("bar: `data` is empty")
    order = ctx.opt.get("sort", "desc")
    pairs = list(zip(cats, vals))
    if order == "desc":
        pairs.sort(key=lambda p: -p[1])
    elif order == "asc":
        pairs.sort(key=lambda p: p[1])
    horizontal = ctx.opt.get("orientation", "horizontal" if len(pairs) > 6 else "vertical") == "horizontal"
    vmin, vmax = min(0, *vals), max(0, *vals)
    keys = [p[0] for p in pairs]
    ctx.svg_attrs["baseline-zero"] = "true"

    if horizontal:
        left = 24 + ctx.label_width(keys) + 14
        plot = ctx.plot_rect(left=left, right=56, top=20, bottom=36)
        # a negative bar's value label sits beyond its end: keep room for it inside the plot,
        # past the nice domain floor, so it never lands on the category labels
        neg_pad = max((textlib.width(ctx.fmt(v), FONT_VALUE, "mono", 500) + 10 for v in vals if v < 0), default=0)
        x = Linear([vmin, vmax], [plot.x + neg_pad, plot.x1], zero=True)
        band = Band(keys, [plot.y, plot.y1], padding_inner=0.28)
        axes.x_linear(ctx, x, plot, title=ctx.opt.get("value_title"))
        axes.y_band(ctx, band, plot)
        x0 = x(0)
        for k, v in pairs:
            x1 = x(v)
            y = band(k)
            color = ctx.mark(k)
            ctx.add(svg.el("rect", svg.title(f"{k}: {ctx.fmt(v)}"), x=float(min(x0, x1)), y=float(y),
                           width=float(abs(x1 - x0)), height=float(band.bandwidth), fill=color,
                           **ctx.len_attrs(v, "value", "x")))
            tx = x1 + (6 if v >= 0 else -6)
            ctx.add_overlay(ctx.mono(tx, y + band.bandwidth / 2 + 4, ctx.fmt(v), size=FONT_VALUE,
                                     role="accent" if ctx.is_focus(k) else "muted",
                                     anchor="start" if v >= 0 else "end", weight=500))
            ctx.anchor(k, x1 + (12 + len(ctx.fmt(v)) * 7 if v >= 0 else -12 - len(ctx.fmt(v)) * 7), y + band.bandwidth / 2)
        axes.baseline(ctx, plot, x=x0)
        return

    plot = ctx.plot_rect(left=64, right=24, top=28, bottom=36)
    neg_pad = 20 if vmin < 0 else 0  # room under the lowest negative bar for its value label
    y = Linear([vmin, vmax], [plot.y1 - neg_pad, plot.y], zero=True)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - 24
    band = Band(keys, [plot.x, plot.x1], padding_inner=0.3)
    axes.y_linear(ctx, y, plot, title=ctx.opt.get("value_title"))
    axes.x_band(ctx, band, plot)
    y0 = y(0)
    for k, v in pairs:
        y1 = y(v)
        x = band(k)
        ctx.add(svg.el("rect", svg.title(f"{k}: {ctx.fmt(v)}"), x=float(x), y=float(min(y0, y1)),
                       width=float(band.bandwidth), height=float(abs(y1 - y0)), fill=ctx.mark(k),
                       **ctx.len_attrs(v, "value", "y")))
        ty = y1 - 7 if v >= 0 else y1 + 15
        ctx.add_overlay(ctx.mono(band.center(k), ty, ctx.fmt(v), size=FONT_VALUE,
                                 role="accent" if ctx.is_focus(k) else "muted", anchor="middle", weight=500))
        ctx.anchor(k, band.center(k), y1 - 22 if v >= 0 else y1 + 22)
    axes.baseline(ctx, plot, y=y0)
