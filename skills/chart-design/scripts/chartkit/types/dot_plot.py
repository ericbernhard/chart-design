"""Cleveland dot plot: position on a common scale, one row per category, 1-6 series."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Band, Linear
from ._cat_common import is_num, mono_w, sans_w

META = {
    "slug": "dot-plot",
    "name": "Dot plot",
    "family": "ranking",
    "encoding": "position",
    "best_for": "Comparing values across many categories when zero isn't meaningful, or two values per category",
    "read": "Each dot's horizontal position is its value on the shared axis. With two series, the line between a row's dots is the change or gap.",
    "why": "Position on a common scale is the most precise encoding (Cleveland rank 1). No bar length implies a zero baseline, so the axis can zoom to where the data lives.",
    "watch": "The axis may start above zero, but the floor is stated under the axis. Past three series per row the dots collide; use small multiples.",
}

MAX_SERIES = 6


def _table(ctx):
    cats = [str(c) for c in ctx.values("x", cast=str)]
    vals = ctx.values("y", cast=None)
    if not cats:
        raise SpecError("dot-plot: `data` is empty")
    ser_col = ctx.field("series", required=False)
    sers = [str(r.get(ser_col)) for r in ctx.data] if ser_col else ["value"] * len(cats)
    cells = {}
    for i, (c, s, v) in enumerate(zip(cats, sers, vals)):
        if v is None:
            continue
        if not is_num(v):
            raise SpecError(f"dot-plot: row {i} column {ctx.enc['y']!r} = {v!r} is not a number")
        if (c, s) in cells:
            what = f"({c!r}, {s!r})" if ser_col else repr(c)
            raise SpecError(f"dot-plot: duplicate row for {what}; one value per category and series")
        cells[(c, s)] = float(v)
    series = list(dict.fromkeys(sers))
    if len(series) > MAX_SERIES:
        raise SpecError(f"dot-plot: {len(series)} series; the budget is {MAX_SERIES}. Highlight one or split into small multiples")
    return list(dict.fromkeys(cats)), series, cells, bool(ser_col)


def _order(ctx, cats, series, cells):
    order = ctx.opt.get("sort", "desc")
    if order not in ("desc", "asc", "none"):
        raise SpecError(f"dot-plot: options.sort = {order!r}; use 'desc', 'asc' or 'none'")
    by = ctx.opt.get("sort_by", series[-1])
    if by not in series:
        raise SpecError(f"dot-plot: options.sort_by = {by!r} is not a series (have: {', '.join(series)})")
    if order == "none":
        return cats
    key = lambda c: cells.get((c, by), float("-inf"))  # noqa: E731
    return sorted(cats, key=key, reverse=(order == "desc"))


def render(ctx) -> None:
    cats, series, cells, multi = _table(ctx)
    cats = _order(ctx, cats, series, cells)
    vals = list(cells.values())
    focus_series = [s for s in series if ctx.is_focus(s)] if multi else []

    def color(s, c):
        if multi:
            if focus_series:
                return ctx.c("accent") if s in focus_series else ctx.c("muted")
            return ctx.series(series.index(s)) if len(series) > 1 else ctx.mark(c)
        return ctx.mark(c)

    value_w = max(mono_w(ctx.fmt(v), FONT_VALUE) for v in vals)
    left = 24 + ctx.label_width(cats) + 14
    plot = ctx.plot_rect(left=left, right=24 + value_w + 12, top=44 if multi else 20, bottom=36)
    zero = bool(ctx.opt.get("zero", False))
    x = Linear([min(vals), max(vals)], [plot.x, plot.x1], zero=zero)
    ctx.svg_attrs["baseline-zero"] = "true" if x.includes_zero else "false"
    band = Band(cats, [plot.y, plot.y1], padding_inner=0, padding_outer=0.5)
    axes.x_linear(ctx, x, plot, title=ctx.opt.get("value_title"))
    axes.y_band(ctx, band, plot)
    if not x.includes_zero:
        ctx.add(ctx.mono(plot.x, plot.y1 + 32, "axis floor ≠ 0", size=9, role="soft"))

    for c in cats:
        cy = band.center(c)
        ctx.add(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(cy), y2=float(cy),
                       stroke=ctx.c("rule"), stroke_width=1, stroke_dasharray="1,3"))
        row = [(s, cells[(c, s)]) for s in series if (c, s) in cells]
        if not row:
            continue
        lo, hi = min(v for _, v in row), max(v for _, v in row)
        if multi and len(row) > 1:
            ctx.add(svg.el("line", x1=float(x(lo)), x2=float(x(hi)), y1=float(cy), y2=float(cy),
                           stroke=ctx.c("rule-solid"), stroke_width=2))
        for s, v in row:
            focal = (s in focus_series) if multi else ctx.is_focus(c)
            name = f"{c} · {s}" if multi else c
            ctx.add(svg.el("circle", svg.title(f"{name}: {v:g}"), cx=float(x(v)), cy=float(cy),
                           r=6.0 if focal else 5.0, fill=color(s, c), stroke=ctx.c("paper"), stroke_width=1))
            ctx.anchor(f"{c}|{s}", x(v), cy)
        # value labels: the row's extremes, outside the dots
        hi_focal = any(ctx.is_focus(s) for s, v in row if v == hi) or ctx.is_focus(c)
        ctx.add_overlay(ctx.mono(x(hi) + 11, cy + 4, ctx.fmt(hi), size=FONT_VALUE,
                                 role="accent" if hi_focal else "muted", weight=500))
        if multi and len(row) > 1 and x(hi) - x(lo) > 4:
            lab = ctx.fmt(lo)
            lo_focal = any(ctx.is_focus(s) for s, v in row if v == lo)
            if x(lo) - 11 - mono_w(lab, FONT_VALUE) > plot.x - 2:
                ctx.add_overlay(ctx.mono(x(lo) - 11, cy + 4, lab, size=FONT_VALUE,
                                         role="accent" if lo_focal else "muted", anchor="end", weight=500))
        ctx.anchor(c, x(hi) + 11 + mono_w(ctx.fmt(hi), FONT_VALUE) + 4, cy)

    if multi:
        _series_labels(ctx, cats[0], series, cells, x, plot, color)


def _series_labels(ctx, top, series, cells, x, plot, color) -> None:
    """Direct labels above the first row's dots; fall back to a legend if they would collide."""
    row = sorted(((s, x(cells[(top, s)])) for s in series if (top, s) in cells), key=lambda t: t[1])
    placed, ok = [], len(row) == len(series)
    for i, (s, px) in enumerate(row):
        w = sans_w(s, FONT_LABEL)
        anchor = "end" if i == 0 and len(row) > 1 else "start" if i == len(row) - 1 and len(row) > 1 else "middle"
        tx = px + (4 if anchor == "end" else -4 if anchor == "start" else 0)
        x0 = tx - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        if placed and x0 < placed[-1] + 8:
            ok = False
        if x0 < 8 or x0 + w > ctx.W - 8:
            ok = False
        placed.append(x0 + w)
        row[i] = (s, px, tx, anchor)
    if not ok:
        for s in series:
            ctx.legend(s, color(s, None), "dot")
        return
    y = plot.y - 14
    for s, px, tx, anchor in row:
        ctx.add_overlay(ctx.label(tx, y, s, role=color(s, None), anchor=anchor))
        ctx.add(svg.el("line", x1=float(px), x2=float(px), y1=float(y + 4), y2=float(plot.y + 2),
                       stroke=ctx.c("rule-solid"), stroke_width=1))
