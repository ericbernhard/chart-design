"""Heatmap: a value for every (row, column) pair, colored on a sequential or diverging ramp."""
from __future__ import annotations

import math

from .. import svg
from ..ctx import FONT_LABEL, FONT_TICK, SpecError
from .. import stats
from ._cat_common import leaf_order, long_table, minus, mono_w, stepped_key

META = {
    "slug": "heatmap",
    "name": "Heatmap",
    "family": "correlation",
    "encoding": "color saturation, with the value printed in each cell",
    "best_for": "Spotting clusters and outliers across two categoric dimensions (feature × month, team × metric)",
    "read": "Rows and columns are categories; a darker cell is a higher value, and the number in the cell is the exact value. Rows and columns are sorted so similar ones sit together.",
    "why": "A grid shows every pair at once, so blocks, stripes and single hot cells stand out. Printing the value fixes color's weak precision (Cleveland rank 7).",
    "watch": "Color alone can't rank two distant cells; read the numbers. Sort by value or cluster, never alphabetically, unless the order itself (months, hours) is the message.",
}

SORTS = ("value", "cluster", "none")


def _order(keys, vectors, how, what):
    if how not in SORTS:
        raise SpecError(f"heatmap: options.sort_{what} = {how!r}; use 'value', 'cluster' or 'none' (data order, for ordinal keys)")
    if how == "none" or len(keys) < 3:
        return keys
    means = {k: sum(v for v in vectors[k] if v is not None) / max(1, sum(v is not None for v in vectors[k])) for k in keys}
    if how == "value":
        return sorted(keys, key=lambda k: -means[k])
    filled = {k: [means[k] if v is None else v for v in vectors[k]] for k in keys}
    dist = [[math.dist(filled[a], filled[b]) for b in keys] for a in keys]
    order = [keys[i] for i in leaf_order(stats.hclust(dist, keys))]
    return order if means[order[0]] >= means[order[-1]] else order[::-1]


def render(ctx) -> None:
    rows, cols, cells = long_table(ctx, "heatmap", "y", "x", "value")
    if not cells:
        raise SpecError("heatmap: no numeric values in `encoding.value`")
    rows = _order(rows, {r: [cells.get((r, c)) for c in cols] for r in rows}, ctx.opt.get("sort_rows", "value"), "rows")
    cols = _order(cols, {c: [cells.get((r, c)) for r in rows] for c in cols}, ctx.opt.get("sort_cols", "value"), "cols")
    vals = list(cells.values())
    lo, hi = ctx.opt.get("domain", [min(vals), max(vals)])
    mid = ctx.opt.get("midpoint")
    if mid is not None:
        span = max(abs(hi - mid), abs(lo - mid)) or 1.0
        paint = lambda v: ctx.div((v - mid) / span)  # noqa: E731
    else:
        paint = lambda v: ctx.seq((v - lo) / ((hi - lo) or 1.0))  # noqa: E731

    left = 24 + ctx.label_width(rows) + 12
    right = 24 + float(ctx.opt.get("callout_space", 0))
    plot = ctx.plot_rect(left=left, right=right, top=34, bottom=46)
    cw, ch = plot.w / len(cols), plot.h / len(rows)
    col_size = FONT_TICK if max(mono_w(str(c), FONT_TICK) for c in cols) < cw - 4 else 10
    for j, c in enumerate(cols):
        x = plot.x + (j + 0.5) * cw
        lab = str(c)
        ctx.add(ctx.label(x, plot.y - 10, lab, size=col_size, role="accent" if ctx.is_focus(c) else "muted",
                          anchor="middle", weight=500))
        ctx.anchor(c, x, plot.y - 24)
    for i, r in enumerate(rows):
        y = plot.y + (i + 0.5) * ch
        ctx.add(ctx.label(plot.x - 10, y + FONT_LABEL * 0.36, r, role="accent" if ctx.is_focus(r) else "ink",
                          anchor="end"))
        ctx.anchor(r, plot.x1 + 8, y)

    show = ctx.opt.get("values", True)
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            x, y = plot.x + j * cw, plot.y + i * ch
            v = cells.get((r, c))
            if v is None:
                ctx.add(svg.el("rect", svg.title(f"{r} · {c}: no data"), x=float(x), y=float(y), width=float(cw),
                               height=float(ch), fill=ctx.c("paper"), stroke=ctx.c("rule-solid"), stroke_width=0.5,
                               stroke_dasharray="2,2"))
                continue
            fill = paint(v)
            ctx.add(svg.el("rect", svg.title(f"{r} · {c}: {v:g}"), x=float(x), y=float(y), width=float(cw),
                           height=float(ch), fill=fill, stroke=ctx.c("paper"), stroke_width=1.5, data_v=f"{v:g}"))
            lab = minus(ctx.fmt(v))
            if show and mono_w(lab, FONT_TICK) < cw - 6 and ch >= 14:
                ctx.add_overlay(ctx.mono(x + cw / 2, y + ch / 2 + 4, lab, role=ctx.text_on(fill), anchor="middle",
                                         weight=500))
            ctx.anchor(f"{r}|{c}", x + cw / 2, y + 4)
    _focus_outline(ctx, rows, cols, plot, cw, ch)
    _key(ctx, plot, paint, lo, hi, mid)


def _focus_outline(ctx, rows, cols, plot, cw, ch) -> None:
    for f in ctx.focus:
        if f in rows:
            i = rows.index(f)
            box = (plot.x, plot.y + i * ch, plot.w, ch)
        elif f in cols:
            j = cols.index(f)
            box = (plot.x + j * cw, plot.y, cw, plot.h)
        elif "|" in f and tuple(f.split("|", 1)) and f.split("|", 1)[0] in rows and f.split("|", 1)[1] in cols:
            r, c = f.split("|", 1)
            box = (plot.x + cols.index(c) * cw, plot.y + rows.index(r) * ch, cw, ch)
        else:
            raise SpecError(f"heatmap: focus {f!r} is not a row, a column, or 'row|column'")
        ctx.add_overlay(svg.el("rect", x=float(box[0] + 1), y=float(box[1] + 1), width=float(box[2] - 2),
                               height=float(box[3] - 2), fill="none", stroke=ctx.c("accent"), stroke_width=2.5))


def _key(ctx, plot, paint, lo, hi, mid) -> None:
    steps = 7
    if mid is None:
        colors = [paint(lo + (hi - lo) * (k + 0.5) / steps) for k in range(steps)]
        labels = (minus(ctx.fmt(lo)), minus(ctx.fmt(hi)), None)
    else:
        span = max(abs(hi - mid), abs(lo - mid))
        colors = [paint(mid - span + 2 * span * (k + 0.5) / steps) for k in range(steps)]
        labels = (minus(ctx.fmt(mid - span)), minus(ctx.fmt(mid + span)), minus(ctx.fmt(mid)))
    title = ctx.opt.get("key_title")
    ctx.add(*stepped_key(ctx, plot.x1, plot.y1 + 14, colors, labels, title=None))
    if title:
        ctx.add(ctx.mono(plot.x1 - steps * 16 - 8, plot.y1 + 22, str(title).upper(), size=9, role="soft",
                         anchor="end", weight=500, letter_spacing="0.12em"))
