"""Lollipop: a bar chart thinned to a stem and a dot. Stem length from zero encodes value."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_VALUE, SpecError
from ..scales import Band, Linear
from ._cat_common import mono_w

META = {
    "slug": "lollipop",
    "name": "Lollipop chart",
    "family": "ranking",
    "encoding": "length (stem from zero) + position (dot)",
    "best_for": "Ranking many categories by one value with less ink than bars",
    "read": "Each stem runs from zero to the category's value; the dot marks the value. Rows are sorted so rank reads top to bottom.",
    "why": "Same length-on-a-common-baseline encoding as a bar chart, with far less ink, so 10-25 sorted categories stay readable and the dots line up as a ranking.",
    "watch": "The value axis must start at zero because the stem is a length. When zero isn't meaningful (scores, temperatures), drop the stems and use a dot plot.",
}


def _pairs(ctx) -> list[tuple[str, float]]:
    cats = [str(c) for c in ctx.values("x", cast=str)]
    vals = ctx.values("y")
    if not cats:
        raise SpecError("lollipop: `data` is empty")
    if len(set(cats)) != len(cats):
        raise SpecError("lollipop: categories in `encoding.x` repeat; one row per category (aggregate first)")
    if any(v is None for v in vals):
        raise SpecError("lollipop: `encoding.y` has missing values; drop those rows or fill them")
    pairs = list(zip(cats, vals))
    order = ctx.opt.get("sort", "desc")
    if order not in ("desc", "asc", "none"):
        raise SpecError(f"lollipop: options.sort = {order!r}; use 'desc', 'asc' or 'none'")
    if order == "desc":
        pairs.sort(key=lambda p: -p[1])
    elif order == "asc":
        pairs.sort(key=lambda p: p[1])
    return pairs


def render(ctx) -> None:
    pairs = _pairs(ctx)
    vals = [v for _, v in pairs]
    keys = [k for k, _ in pairs]
    vmin, vmax = min(0, *vals), max(0, *vals)
    ctx.svg_attrs["baseline-zero"] = "true"
    orient = ctx.opt.get("orientation", "horizontal")
    if orient not in ("horizontal", "vertical"):
        raise SpecError(f"lollipop: options.orientation = {orient!r}; use 'horizontal' or 'vertical'")

    if orient == "horizontal":
        left = 24 + ctx.label_width(keys) + 14
        right = 32 + max(mono_w(ctx.fmt(v), FONT_VALUE) for v in vals)
        plot = ctx.plot_rect(left=left, right=right, top=20, bottom=36)
        x = Linear([vmin, vmax], [plot.x, plot.x1], zero=True)
        band = Band(keys, [plot.y, plot.y1], padding_inner=0, padding_outer=0.5)
        axes.x_linear(ctx, x, plot, title=ctx.opt.get("value_title"))
        axes.y_band(ctx, band, plot)
        x0 = x(0)
        for k, v in pairs:
            x1, cy = x(v), band.center(k)
            focal = ctx.is_focus(k)
            color = ctx.mark(k)
            sw = 2.5 if focal else 2.0
            ctx.add(svg.el("rect", svg.title(f"{k}: {v:g}"), x=float(min(x0, x1)), y=float(cy - sw / 2),
                           width=float(abs(x1 - x0)), height=float(sw), fill=color,
                           **ctx.len_attrs(v, "value", "x")))
            ctx.add(svg.el("circle", svg.title(f"{k}: {v:g}"), cx=float(x1), cy=float(cy), r=6.0 if focal else 5.0,
                           fill=color, stroke=ctx.c("paper"), stroke_width=1))
            lab = ctx.fmt(v)
            tx = x1 + (11 if v >= 0 else -11)
            ctx.add_overlay(ctx.mono(tx, cy + 4, lab, size=FONT_VALUE, role="accent" if focal else "muted",
                                     anchor="start" if v >= 0 else "end", weight=500))
            w = mono_w(lab, FONT_VALUE)
            ctx.anchor(k, tx + (w + 4 if v >= 0 else -w - 4), cy)
        axes.baseline(ctx, plot, x=x0)
        return

    plot = ctx.plot_rect(left=64, right=24, top=28, bottom=36)
    y = Linear([vmin, vmax], [plot.y1, plot.y], zero=True)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - 24
    band = Band(keys, [plot.x, plot.x1], padding_inner=0, padding_outer=0.5)
    axes.y_linear(ctx, y, plot, title=ctx.opt.get("value_title"))
    axes.x_band(ctx, band, plot)
    y0 = y(0)
    for k, v in pairs:
        y1, cx = y(v), band.center(k)
        focal = ctx.is_focus(k)
        color = ctx.mark(k)
        sw = 2.5 if focal else 2.0
        ctx.add(svg.el("rect", svg.title(f"{k}: {v:g}"), x=float(cx - sw / 2), y=float(min(y0, y1)),
                       width=float(sw), height=float(abs(y1 - y0)), fill=color, **ctx.len_attrs(v, "value", "y")))
        ctx.add(svg.el("circle", svg.title(f"{k}: {v:g}"), cx=float(cx), cy=float(y1), r=6.0 if focal else 5.0,
                       fill=color, stroke=ctx.c("paper"), stroke_width=1))
        ty = y1 - 12 if v >= 0 else y1 + 20
        ctx.add_overlay(ctx.mono(cx, ty, ctx.fmt(v), size=FONT_VALUE, role="accent" if focal else "muted",
                                 anchor="middle", weight=500))
        ctx.anchor(k, cx, ty - 14 if v >= 0 else ty + 10)
    axes.baseline(ctx, plot, y=y0)
