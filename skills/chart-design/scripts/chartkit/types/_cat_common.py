"""Shared helpers for the categoric and multivariate types (pie, radar, heatmap, correlogram, ...).

Underscore module: the registry skips it. Colors still come only from ctx.
"""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_TICK, SpecError


def polar(cx: float, cy: float, r: float, a: float) -> tuple[float, float]:
    """Angle in radians, 0 = 12 o'clock, clockwise (matches svg.arc_path)."""
    return cx + r * math.sin(a), cy - r * math.cos(a)


def side_anchor(a: float, eps: float = 0.15) -> str:
    s = math.sin(a)
    return "start" if s > eps else "end" if s < -eps else "middle"


def spread(items: list[tuple[str, float]], min_gap: float, lo: float, hi: float) -> dict:
    """Nudge label y positions apart (at least `min_gap`), keeping them inside [lo, hi]."""
    order = sorted(items, key=lambda t: t[1])
    ys = [max(lo, min(hi, y)) for _, y in order]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + min_gap)
    if ys and ys[-1] > hi:
        ys[-1] = hi
        for i in range(len(ys) - 2, -1, -1):
            ys[i] = min(ys[i], ys[i + 1] - min_gap)
    return {k: y for (k, _), y in zip(order, ys)}


def halo(ctx, x, y, s, **kw) -> str:
    """A label with a paper-colored outline so it stays legible over lines and points."""
    return ctx.label(x, y, s, stroke=ctx.c("paper"), stroke_width=3, paint_order="stroke",
                     stroke_linejoin="round", **kw)


def rows_or_raise(ctx, slug: str) -> list[dict]:
    data = ctx.data
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        raise SpecError(f"{slug}: `data` must be a non-empty list of row objects")
    return data


def is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def wide_columns(ctx, slug: str, channel: str = "columns", exclude=(), min_cols: int = 2,
                 max_cols: int | None = None) -> tuple[list[str], list[list[float]]]:
    """Numeric columns of wide data. `encoding.<channel>` lists them; default = every numeric column."""
    data = rows_or_raise(ctx, slug)
    cols = ctx.enc.get(channel)
    if cols is None:
        cols = [k for k, v in data[0].items() if is_num(v) and k not in exclude]
    if not isinstance(cols, list) or not all(isinstance(c, str) for c in cols):
        raise SpecError(f"{slug}: `encoding.{channel}` must be a list of column names")
    have = ", ".join(data[0].keys())
    for c in cols:
        if c not in data[0]:
            raise SpecError(f"{slug}: encoding.{channel} names {c!r}, which is not a column (have: {have})")
    if len(cols) < min_cols:
        raise SpecError(f"{slug}: needs at least {min_cols} numeric columns in `encoding.{channel}` (got {len(cols)})")
    if max_cols and len(cols) > max_cols:
        raise SpecError(f"{slug}: {len(cols)} columns in `encoding.{channel}`; the budget is {max_cols}")
    matrix = []
    for c in cols:
        col = []
        for i, row in enumerate(data):
            v = row.get(c)
            if not is_num(v):
                raise SpecError(f"{slug}: row {i} column {c!r} = {v!r} is not a number (fill or drop the row)")
            col.append(float(v))
        matrix.append(col)
    return cols, matrix


def long_table(ctx, slug: str, row_ch: str, col_ch: str, val_ch: str):
    """Long rows (row key, col key, value) -> (row keys, col keys, {(r, c): v}) in data order."""
    rows = [str(v) for v in ctx.values(row_ch, cast=str)]
    cols = [str(v) for v in ctx.values(col_ch, cast=str)]
    vals = ctx.values(val_ch, cast=None)
    cells = {}
    for i, (r, c, v) in enumerate(zip(rows, cols, vals)):
        if v is None:
            continue
        if not is_num(v):
            raise SpecError(f"{slug}: row {i} column {ctx.enc[val_ch]!r} = {v!r} is not a number")
        if (r, c) in cells:
            raise SpecError(f"{slug}: duplicate row for ({r!r}, {c!r}); aggregate before charting")
        cells[(r, c)] = float(v)
    return list(dict.fromkeys(rows)), list(dict.fromkeys(cols)), cells


def leaf_order(tree: dict) -> list[int]:
    if "children" not in tree:
        return list(tree["members"])
    out = []
    for ch in tree["children"]:
        out += leaf_order(ch)
    return out


def stepped_key(ctx, x: float, y: float, colors: list[str], labels: tuple[str, str, str | None],
                title: str | None = None, sw: float = 16, sh: float = 8) -> list[str]:
    """Discrete swatch key (no gradients). `x` is the right edge; labels sit under the swatches."""
    n = len(colors)
    x0 = x - n * sw
    out = []
    if title:
        out.append(ctx.mono(x0, y - 6, title.upper(), size=9, role="soft", weight=500, letter_spacing="0.12em"))
    for i, c in enumerate(colors):
        out.append(svg.el("rect", x=float(x0 + i * sw), y=float(y), width=float(sw), height=float(sh), fill=c,
                          stroke=ctx.c("rule-solid"), stroke_width=0.5))
    lo, hi, mid = labels
    out.append(ctx.mono(x0, y + sh + 12, lo, size=10, role="muted"))
    out.append(ctx.mono(x, y + sh + 12, hi, size=10, role="muted", anchor="end"))
    if mid is not None:
        out.append(ctx.mono(x0 + n * sw / 2, y + sh + 12, mid, size=10, role="muted", anchor="middle"))
    return out


def mono_w(s: str, size: float = FONT_TICK) -> float:
    return textlib.width(s, size, "mono")


def sans_w(s: str, size: float = 12, weight: int = 600) -> float:
    return textlib.width(s, size, "sans", weight)


def minus(s: str) -> str:
    return s.replace("-", "−")
