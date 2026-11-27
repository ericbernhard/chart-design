"""Correlogram: the Pearson correlation of every pair of numeric variables, as a triangle of cells."""
from __future__ import annotations

from .. import stats, svg
from ..ctx import FONT_LABEL, FONT_TICK, SpecError
from ._cat_common import leaf_order, minus, mono_w, sans_w, stepped_key, wide_columns

META = {
    "slug": "correlogram",
    "name": "Correlogram",
    "family": "correlation",
    "encoding": "color hue and saturation on a diverging ramp centered on r = 0, with r printed in each cell",
    "best_for": "Screening which of 4-12 numeric variables move together before choosing pairs to plot",
    "read": "Each cell is the correlation between the variable on its row and the variable named at the top of its column (the names run down the diagonal). Blue is positive, red negative, pale near zero; the number is Pearson's r.",
    "why": "One triangle shows every pairwise relationship, and ordering the variables by clustering puts the ones that move together side by side.",
    "watch": "r only measures straight-line association and is easily moved by outliers. Always follow up a strong cell with the scatter plot of that pair. Correlation is not causation.",
}


def render(ctx) -> None:
    label_col = ctx.enc.get("label")
    cols, matrix = wide_columns(ctx, "correlogram", exclude=(label_col,), min_cols=3, max_cols=14)
    n = len(matrix[0])
    if n < 5:
        raise SpecError(f"correlogram: only {n} rows; correlations from fewer than 5 observations are noise")
    r = stats.corr_matrix(matrix)
    order = ctx.opt.get("order", "cluster")
    if order not in ("cluster", "none"):
        raise SpecError(f"correlogram: options.order = {order!r}; use 'cluster' or 'none'")
    idx = list(range(len(cols)))
    if order == "cluster":
        dist = [[1 - abs(r[i][j]) for j in idx] for i in idx]
        idx = leaf_order(stats.hclust(dist, cols))
    names = [cols[i] for i in idx]
    k = len(names)

    name_w = max(sans_w(c, FONT_LABEL) for c in names)
    top, bottom = 20, ctx.bottom_reserved() + 52
    avail_h = ctx.H - top - bottom
    cell = min(avail_h / k, (ctx.W - 48 - name_w - 24) / k, 78)
    x0 = 24 + max(0.0, (ctx.W - 48 - (k * cell + name_w + 12)) / 2 * (0 if ctx.spec.get("annotations") else 1))
    y0 = top + (avail_h - k * cell) / 2
    show = cell >= mono_w("−0.00", FONT_TICK) + 8

    for a in range(k):
        cy = y0 + a * cell
        for b in range(a):
            rv = r[idx[a]][idx[b]]
            fill = ctx.div(rv)
            x = x0 + b * cell
            pair = f"{names[a]} × {names[b]}: r = {rv:.4f} (n = {n})"
            ctx.add(svg.el("rect", svg.title(pair), x=float(x), y=float(cy), width=float(cell), height=float(cell),
                           fill=fill, stroke=ctx.c("paper"), stroke_width=1.5, data_v=f"{rv:.4f}"))
            if show:
                ctx.add_overlay(ctx.mono(x + cell / 2, cy + cell / 2 + 4, minus(f"{rv:.2f}"), role=ctx.text_on(fill),
                                         anchor="middle", weight=500))
            for key in (f"{names[a]}|{names[b]}", f"{names[b]}|{names[a]}"):
                ctx.anchor(key, x + cell / 2, cy + cell / 2 - 12)
        # the diagonal cell carries the variable's name: it labels both this row and this column
        dx = x0 + a * cell
        focal = ctx.is_focus(names[a])
        ctx.add_overlay(ctx.label(dx + 8, cy + cell / 2 + 4, names[a], role="accent" if focal else "ink"))
        ctx.anchor(names[a], dx + 14 + sans_w(names[a], FONT_LABEL), cy + cell / 2)
    _focus(ctx, names, x0, y0, cell)
    steps = [-1 + 2 * (i + 0.5) / 9 for i in range(9)]
    key_x = x0 + k * cell + name_w + 12 if ctx.spec.get("annotations") else x0 + k * cell
    key_x = min(key_x, ctx.W - 24)
    ctx.add(*stepped_key(ctx, key_x, y0 + k * cell + 22, [ctx.div(t) for t in steps], ("−1", "+1", "0"),
                         title="Pearson r", sw=14))


def _focus(ctx, names, x0, y0, cell) -> None:
    for f in ctx.focus:
        if f in names:
            continue
        parts = f.split("|")
        if len(parts) != 2 or parts[0] not in names or parts[1] not in names or parts[0] == parts[1]:
            raise SpecError(f"correlogram: focus {f!r} must be a variable name or 'A|B' for a pair")
        a, b = sorted((names.index(parts[0]), names.index(parts[1])), reverse=True)
        x, y = x0 + b * cell, y0 + a * cell
        ctx.add_overlay(svg.el("rect", x=float(x - 2), y=float(y - 2), width=float(cell + 4), height=float(cell + 4),
                               fill="none", stroke=ctx.c("accent"), stroke_width=3))
        ctx.add_overlay(svg.el("rect", x=float(x + 1), y=float(y + 1), width=float(cell - 2), height=float(cell - 2),
                               fill="none", stroke=ctx.c("paper"), stroke_width=1.5))
