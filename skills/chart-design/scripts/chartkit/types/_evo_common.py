"""Shared helpers for the evolution-family types (multi-line, area, stacks, slope, sparkline, small multiples).

Underscore module: the registry skips it. Nothing here draws a chart on its own.
"""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Linear, Time, parse_date
from .. import text as textlib


def _date_key(slug: str, v, i: int):
    try:
        return parse_date(v)
    except (TypeError, ValueError) as exc:
        raise SpecError(f"{slug}: row {i} has x = {v!r}, which is not a date "
                        "(use YYYY, YYYY-MM or YYYY-MM-DD)") from exc


def _num(slug: str, col: str, v, i: int):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError) as exc:
        raise SpecError(f"{slug}: row {i} column {col!r} = {v!r} is not numeric (use a number or null)") from exc


def long_series(ctx, need_series: bool = True) -> tuple[list[str], list[str], dict]:
    """Long-format time series: one row per (series, date).

    Returns (dates sorted in time, series keys in first-seen order, table[key][date] -> float | None).
    A date missing for a series is stored as None (a gap), never interpolated.
    """
    slug = ctx.meta["slug"]
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError(f"{slug}: `data` must be a non-empty list of rows")
    xcol, ycol = ctx.field("x"), ctx.field("y")
    scol = ctx.field("series", required=need_series)
    dates, keys, table, parsed = [], [], {}, {}
    for i, row in enumerate(ctx.data):
        d = str(row.get(xcol))
        if d not in parsed:
            parsed[d] = _date_key(slug, row.get(xcol), i)
            dates.append(d)
        k = str(row.get(scol)) if scol else "value"
        if scol and row.get(scol) in (None, ""):
            raise SpecError(f"{slug}: row {i} has no `{scol}` (encoding.series); every row names its series")
        if k not in table:
            table[k] = {}
            keys.append(k)
        if d in table[k]:
            raise SpecError(f"{slug}: series {k!r} has two rows for {d}; one value per series per date")
        table[k][d] = _num(slug, ycol, row.get(ycol), i)
    dates.sort(key=lambda d: parsed[d])
    for k in keys:
        for d in dates:
            table[k].setdefault(d, None)
    if len(dates) < 2:
        raise SpecError(f"{slug}: needs at least two dates in encoding.x = {xcol!r}")
    return dates, keys, table


def runs(points):
    """Split [(x, y|None)] into unbroken runs of [(x, y)]; None breaks the run."""
    out, cur = [], []
    for x, y in points:
        if y is None:
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append((x, y))
    if cur:
        out.append(cur)
    return out


def spread(desired: list[float], gap: float, lo: float, hi: float) -> list[float]:
    """Move label baselines apart so neighbours are >= gap, keeping order and staying in [lo, hi]."""
    if not desired:
        return []
    order = sorted(range(len(desired)), key=lambda i: desired[i])
    ys = [min(max(desired[i], lo), hi) for i in order]
    for _ in range(4):
        for j in range(1, len(ys)):
            if ys[j] - ys[j - 1] < gap:
                ys[j] = ys[j - 1] + gap
        if ys[-1] > hi:
            ys[-1] = hi
            for j in range(len(ys) - 2, -1, -1):
                if ys[j + 1] - ys[j] < gap:
                    ys[j] = ys[j + 1] - gap
        if ys[0] < lo:
            ys[0] = lo
        else:
            break
    out = [0.0] * len(desired)
    for pos, i in enumerate(order):
        out[i] = ys[pos]
    return out


def time_frame(ctx, y_domain, right: float, zero: bool = True):
    """Plot rect sized for the y tick column, and its Linear y scale. Returns (plot, y)."""
    plot = ctx.plot_rect(left=64, right=right, top=28, bottom=32)
    y = Linear(y_domain, [plot.y1, plot.y], zero=zero)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - right
    return plot, y


def label_width(ctx, s: str, size=FONT_LABEL, weight=600) -> float:
    return textlib.width(str(s), size, "sans", weight)


def value_width(ctx, s: str, size=FONT_VALUE) -> float:
    return textlib.width(str(s), size, "mono")


def make_time(dates, plot) -> Time:
    return Time(dates, [plot.x, plot.x1])


def palette_or_muted(ctx, keys: list[str], limit: int = 6) -> dict:
    """Series colors: focus -> accent and the rest muted; no focus and <= limit series -> series palette."""
    if ctx.focus:
        missing = [f for f in ctx.focus if f not in keys]
        if missing:
            raise SpecError(f"{ctx.meta['slug']}: focus {missing[0]!r} is not a series (have: {', '.join(keys)})")
        return {k: ctx.mark(k) for k in keys}
    if len(keys) > limit:
        raise SpecError(f"{ctx.meta['slug']}: {len(keys)} series and no `focus`. Name 1-2 series in `focus` "
                        f"(the rest go muted) or switch to small-multiples; the palette stops at {limit}")
    return {k: ctx.series(i) for i, k in enumerate(keys)}


def name_value(ctx, x: float, y: float, name: str, value: str, color: str, anchor: str = "start",
               value_first: bool = False, size=FONT_LABEL) -> str:
    """One <text>: a sans name and a mono value as tspans, so the browser spaces them (no width guesswork)."""
    nm = svg.el("tspan", svg.esc(name), font_family=ctx.c("font-sans"), font_weight=600, font_size=size)
    val = svg.el("tspan", svg.esc(value), font_family=ctx.c("font-mono"), font_weight=500, font_size=FONT_VALUE,
                 dx="6")
    if value_first:
        val = svg.el("tspan", svg.esc(value), font_family=ctx.c("font-mono"), font_weight=500, font_size=FONT_VALUE)
        nm = svg.el("tspan", svg.esc(name), font_family=ctx.c("font-sans"), font_weight=600, font_size=size, dx="6")
        body = val + nm
    else:
        body = nm + val
    return svg.el("text", body, x=float(x), y=float(y), fill=color, font_size=size,
                  font_family=ctx.c("font-sans"), text_anchor=None if anchor == "start" else anchor)


def y_title(ctx, plot, title: str | None) -> None:
    """Value-axis title left-aligned above the tick column.

    Works around axes.y_linear(title=...), which end-anchors the title at plot.x - 8 and so runs
    past the left edge of the viewBox whenever the title is wider than the tick labels.
    """
    if title:
        axes.axis_title(ctx, title, 24, plot.y - 12, anchor="start")


def y_axis(ctx, scale, plot, f, grid: bool = True) -> None:
    """Left value axis with an explicit tick formatter (axes.y_linear only reads the spec's format)."""
    out = []
    for t in scale.ticks():
        yy = scale(t)
        is_zero = abs(t) < 1e-12
        if grid or is_zero:
            out.append(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(yy), y2=float(yy),
                              stroke=ctx.c("rule-solid") if is_zero else ctx.c("rule"), stroke_width=1))
        out.append(ctx.mono(plot.x - 8, yy + 4, f(t), anchor="end"))
    ctx.add(svg.g(out, class_="axis axis-y"))
