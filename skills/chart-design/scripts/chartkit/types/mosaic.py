"""Mosaic (Marimekko of counts): column width = column total, tile height = row share. Tile area ∝ count."""
from __future__ import annotations

from .. import svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ._cat_bars import MAX_SERIES
from ._cat_common import long_table, mono_w, sans_w, spread
from .. import text as textlib

META = {
    "slug": "mosaic",
    "name": "Mosaic plot",
    "family": "part-to-whole",
    "encoding": "area (width × height ∝ count); column width = column share, tile height = row share within the column",
    "best_for": "Showing how two categoric variables split one population, when both the size of each group and its mix matter",
    "read": "Each column is one category of the first variable; its width is that category's share of everyone. Tiles split the column by the second variable; height is the share within the column, and each tile's area is its count.",
    "why": "A percent-stacked bar hides how big each column is. The mosaic keeps it, so 'most of the churn comes from the biggest segment' and 'the smallest segment churns at the highest rate' are both visible.",
    "watch": "Area is a weak encoding (Cleveland rank 5): read the printed shares, not the tile sizes. Keep both variables to about six categories; thin columns can't hold labels.",
}


def render(ctx) -> None:
    rows, cols, cells = long_table(ctx, "mosaic", "y", "x", "value")
    if any(v < 0 for v in cells.values()):
        raise SpecError("mosaic: counts must be zero or positive")
    if len(rows) > MAX_SERIES or len(cols) > 8:
        raise SpecError(f"mosaic: {len(cols)} columns × {len(rows)} rows; keep to ≤8 columns and ≤{MAX_SERIES} rows "
                        "(merge small categories into 'Other')")
    ctotal = {c: sum(cells.get((r, c), 0.0) for r in rows) for c in cols}
    if any(t <= 0 for t in ctotal.values()):
        raise SpecError(f"mosaic: column {next(c for c, t in ctotal.items() if t <= 0)!r} has no counts; drop it")
    if ctx.opt.get("sort_cols", "total") == "total":
        cols = sorted(cols, key=lambda c: -ctotal[c])
    N = sum(ctotal.values())
    has_focus = any(ctx.is_focus(r) for r in rows)

    def color(r):
        if has_focus:
            return ctx.mark(r)
        return ctx.series(rows.index(r))

    name_w = max(sans_w(r, FONT_LABEL - 1) for r in rows)
    plot = ctx.plot_rect(left=24, right=36 + name_w + float(ctx.opt.get("callout_space", 0)), top=20, bottom=50)
    gx, gy = 4.0, 2.0
    avail_w = plot.w - gx * (len(cols) - 1)
    avail_h = plot.h - gy * (len(rows) - 1)   # same gap budget in every column keeps area ∝ count
    x = plot.x
    for c in cols:
        w = avail_w * ctotal[c] / N
        y = plot.y1
        for r in rows:
            v = cells.get((r, c), 0.0)
            h = avail_h * v / ctotal[c]
            y -= h
            fill = color(r)
            share = v / ctotal[c]
            tip = f"{c} · {r}: {v:g} ({share * 100:.2f}% of {c}; {v / N * 100:.2f}% of all {N:g})"
            if v > 0:
                ctx.add(svg.el("rect", svg.title(tip), x=float(x), y=float(y), width=float(w), height=float(h), fill=fill,
                               **ctx.area_attrs(v, "count")))
                lab = f"{share * 100:.0f}%"
                if w >= mono_w(lab, FONT_VALUE) + 8 and h >= 16:
                    ctx.add_overlay(ctx.mono(x + w / 2, y + h / 2 + 4, lab, size=FONT_VALUE, role=ctx.text_on(fill),
                                             anchor="middle", weight=500))
            ctx.anchor(f"{c}|{r}", x + w / 2, y + h / 2)
            y -= gy
        _col_label(ctx, c, ctotal[c], N, x, w, plot, last=(c == cols[-1]))
        x += w + gx
    _row_labels(ctx, rows, cols, cells, ctotal, avail_h, gy, plot, color)


def _col_label(ctx, c, total, N, x, w, plot, last: bool) -> None:
    """Name and share under each column. The last column may run into the free right margin."""
    focal = ctx.is_focus(c)
    sub = f"{total / N * 100:.0f}% · {ctx.fmt(total)}"
    room = (ctx.W - 24 - x) if last else w - 2
    wide = last and max(sans_w(str(c), FONT_LABEL), mono_w(sub, 10)) > w
    tx, anchor = (x, "start") if wide else (x + w / 2, "middle")
    name = textlib.truncate(str(c), max(room, 24), FONT_LABEL)
    ctx.add(ctx.label(tx, plot.y1 + 18, name, role="accent" if focal else "ink", anchor=anchor))
    if mono_w(sub, 10) > room:
        sub = f"{total / N * 100:.0f}%"
    ctx.add(ctx.mono(tx, plot.y1 + 33, sub, size=10, role="muted", anchor=anchor))
    ctx.anchor(c, x + w / 2, plot.y1 + 40)


def _row_labels(ctx, rows, cols, cells, ctotal, avail_h, gy, plot, color) -> None:
    """Row names right of the last column, at each tile's middle, nudged apart when tiles are thin."""
    last = cols[-1]
    y = plot.y1
    mids = []
    for r in rows:
        h = avail_h * cells.get((r, last), 0.0) / ctotal[last]
        mids.append((r, y - h / 2))
        y -= h + gy
    placed = spread(mids, 15, plot.y + 6, plot.y1 - 2)
    lx = plot.x1 + 10
    for r, my in mids:
        ty = placed[r]
        if abs(ty - my) > 2:
            ctx.add(svg.el("line", x1=float(plot.x1 + 2), x2=float(lx - 3), y1=float(my), y2=float(ty),
                           stroke=ctx.c("rule-solid"), stroke_width=1))
        ctx.add_overlay(ctx.label(lx, ty + 4, r, size=FONT_LABEL - 1, role=color(r)))
        ctx.anchor(r, lx + sans_w(r, FONT_LABEL - 1) + 6, ty)
