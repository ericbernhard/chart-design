"""Shared table + color logic for grouped, stacked and percent-stacked bars (long data: x, series, y)."""
from __future__ import annotations

from ..ctx import SpecError
from ._cat_common import is_num

MAX_SERIES = 6


def table(ctx, slug: str, allow_negative: bool = True):
    """Return (categories, series, {(cat, series): value}) in data order; validates every row."""
    cats = [str(c) for c in ctx.values("x", cast=str)]
    if not cats:
        raise SpecError(f"{slug}: `data` is empty")
    sers = [str(s) for s in ctx.values("series", cast=str)]
    vals = ctx.values("y", cast=None)
    cells = {}
    for i, (c, s, v) in enumerate(zip(cats, sers, vals)):
        if v is None:
            continue
        if not is_num(v):
            raise SpecError(f"{slug}: row {i} column {ctx.enc['y']!r} = {v!r} is not a number")
        if v < 0 and not allow_negative:
            raise SpecError(f"{slug}: row {i} has a negative value ({v:g}); stacked segments must be ≥ 0. "
                            "Use a grouped-bar or a diverging bar for signed values")
        if (c, s) in cells:
            raise SpecError(f"{slug}: duplicate row for ({c!r}, {s!r}); one value per category and series")
        cells[(c, s)] = float(v)
    series = list(dict.fromkeys(sers))
    if len(series) > MAX_SERIES:
        raise SpecError(f"{slug}: {len(series)} series; the palette tells apart {MAX_SERIES}. "
                        "Merge the small ones into 'Other' or split into small multiples")
    return list(dict.fromkeys(cats)), series, cells


def series_color(ctx, series: list[str]):
    """Focal series in accent; with a focus the rest are muted (2 series) or take palette colors
    outside the accent's hue family (3+), so nothing competes with the focus."""
    focus = [s for s in series if ctx.is_focus(s)]

    def color(s):
        if s in focus:
            return ctx.c("accent")
        if focus and len(series) == 2:
            return ctx.c("muted")
        rest = [x for x in series if x not in focus]
        return ctx.context_series(rest.index(s)) if focus else ctx.series(rest.index(s))
    return color


def sort_categories(ctx, slug: str, cats, key, default: str = "desc"):
    order = ctx.opt.get("sort", default)
    if order not in ("desc", "asc", "none"):
        raise SpecError(f"{slug}: options.sort = {order!r}; use 'desc', 'asc' or 'none' (data order, for ordinal categories)")
    if order == "none":
        return list(cats)
    return sorted(cats, key=key, reverse=(order == "desc"))
