"""PCA biplot: observations on the first two principal components, with variable loadings as arrows."""
from __future__ import annotations

import math

from .. import axes, stats, svg
from ..ctx import FONT_LABEL, SpecError
from ..scales import Linear
from ._cat_common import halo, sans_w, spread, wide_columns

META = {
    "slug": "pca",
    "name": "PCA biplot",
    "family": "correlation",
    "encoding": "position on the first two principal components; arrows show each variable's loading",
    "best_for": "Showing which observations are alike across 4-10 numeric variables, for a technical audience",
    "read": "Each dot is one observation placed by its scores on the two components that explain the most variance (axis titles give the share). Dots close together are alike. Arrows point where each variable increases; arrows pointing the same way move together.",
    "why": "It compresses many correlated measures into a map of similarity, so groups and outliers that no single variable reveals become visible.",
    "watch": "Components are abstractions; name them only from the arrows, and report the variance they explain. Variables are standardized first, so units don't matter but outliers do. For non-technical readers, show the two or three original variables instead.",
}


def render(ctx) -> None:
    label_col = ctx.enc.get("label")
    group_col = ctx.enc.get("group")
    for ch, col in (("label", label_col), ("group", group_col)):
        if col is not None:
            ctx.field(ch)
    cols, matrix = wide_columns(ctx, "pca", exclude=(label_col, group_col), min_cols=3, max_cols=12)
    n = len(matrix[0])
    if n < 10:
        raise SpecError(f"pca: only {n} rows; PCA needs at least 10 observations (30+ is better)")
    if any(stats.stdev(c) == 0 for c in matrix):
        bad = [c for c, m in zip(cols, matrix) if stats.stdev(m) == 0]
        raise SpecError(f"pca: column(s) {', '.join(bad)} never vary; drop them from encoding.columns")
    res = stats.pca(matrix, components=2)
    scores, loadings, expl = res["scores"], res["loadings"], res["explained"]
    labels = [str(r.get(label_col, i + 1)) for i, r in enumerate(ctx.data)] if label_col else [str(i + 1) for i in range(n)]
    groups = [str(r.get(group_col)) for r in ctx.data] if group_col else [""] * n
    gnames = list(dict.fromkeys(groups))
    if group_col and len(gnames) > 6 and not any(ctx.is_focus(g) for g in gnames):
        raise SpecError(f"pca: {len(gnames)} groups; the palette tells apart 6. Put one group in `focus` (the rest go grey)")

    plot = ctx.plot_rect(left=60, right=40, top=34, bottom=44)
    xs, ys = [s[0] for s in scores], [s[1] for s in scores]
    lim_x = max(abs(v) for v in xs) * 1.12
    lim_y = max(abs(v) for v in ys) * 1.12
    unit = min(plot.w / (2 * lim_x), plot.h / (2 * lim_y))   # equal pixels per unit on both components
    hx, hy = plot.w / (2 * unit), plot.h / (2 * unit)
    x = Linear([-hx, hx], [plot.x, plot.x1], nice_ticks=False)
    y = Linear([-hy, hy], [plot.y1, plot.y], nice_ticks=False)
    ctx.svg_attrs["baseline-zero"] = "false"
    axes.y_linear(ctx, y, plot, fmt_key="pc_format")
    axes.axis_title(ctx, f"PC2 · {expl[1] * 100:.0f}% of variance", 24, plot.y - 14)
    axes.x_linear(ctx, x, plot, title=f"PC1 · {expl[0] * 100:.0f}% of variance", fmt_key="pc_format")

    focus_groups = [g for g in gnames if ctx.is_focus(g)] if group_col else []

    def color(g, lab):
        if ctx.is_focus(lab) or g in focus_groups:
            return ctx.c("accent")
        if focus_groups or not group_col or len(gnames) > 6:
            return ctx.c("muted")
        return ctx.series(gnames.index(g))

    if ctx.opt.get("loadings", True):
        _loadings(ctx, cols, loadings, x, y, lim_x, lim_y)
    order = sorted(range(n), key=lambda i: ctx.is_focus(labels[i]) or groups[i] in focus_groups)
    for i in order:
        focal = ctx.is_focus(labels[i])
        cx, cy = x(xs[i]), y(ys[i])
        tip = f"{labels[i]}" + (f" ({groups[i]})" if group_col else "") + f": PC1 {xs[i]:.3f}, PC2 {ys[i]:.3f}"
        ctx.add(svg.el("circle", svg.title(tip), cx=float(cx), cy=float(cy), r=5.5 if focal else 4.0,
                       fill=color(groups[i], labels[i]), stroke=ctx.c("paper"), stroke_width=1,
                       fill_opacity=None if focal else 0.9))
        ctx.anchor(labels[i], cx, cy)
        if focal:
            ctx.add_overlay(halo(ctx, cx + 9, cy - 7, labels[i], role="accent"))
    if group_col:
        _group_labels(ctx, gnames, groups, xs, ys, x, y, color)


def _loadings(ctx, cols, loadings, x, y, lim_x, lim_y) -> None:
    """Arrows from the origin, scaled together so the longest reaches ~85% of the score range.

    Labels sit just past each arrowhead; labels on the same side are nudged apart vertically.
    """
    longest = max(math.hypot(a, b) for a, b in loadings) or 1.0
    k = 0.85 * min(lim_x, lim_y) / longest
    ox, oy = x(0), y(0)
    stroke = ctx.c("link")
    sides: dict[str, list] = {"start": [], "end": [], "middle": []}
    for c, (a, b) in zip(cols, loadings):
        tx, ty = x(a * k), y(b * k)
        ang = math.atan2(ty - oy, tx - ox)
        ctx.add(svg.el("line", svg.title(f"{c}: loading PC1 {a:.3f}, PC2 {b:.3f}"), x1=float(ox), y1=float(oy),
                       x2=float(tx), y2=float(ty), stroke=stroke, stroke_width=1.25))
        head = [(tx, ty), (tx - 7 * math.cos(ang - 0.4), ty - 7 * math.sin(ang - 0.4)),
                (tx - 7 * math.cos(ang + 0.4), ty - 7 * math.sin(ang + 0.4))]
        ctx.add(svg.el("path", d=svg.path_d(head, close=True), fill=stroke))
        lx, ly = tx + 8 * math.cos(ang), ty + 8 * math.sin(ang)
        anchor = "start" if math.cos(ang) > 0.25 else "end" if math.cos(ang) < -0.25 else "middle"
        ly += 4 + (6 if math.sin(ang) > 0.6 else -2 if math.sin(ang) < -0.6 else 0)
        sides[anchor].append((c, lx, ly))
        ctx.anchor(c, tx, ty)
    for anchor, items in sides.items():
        ys = spread([(c, ly) for c, _, ly in items], 15, y.r1 + 12, y.r0 - 4)
        for c, lx, ly in items:
            ctx.add_overlay(halo(ctx, lx, ys[c], c, size=11, role="link", anchor=anchor, weight=500))


def _group_labels(ctx, gnames, groups, xs, ys, x, y, color) -> None:
    """Each group's name just beyond its outermost member, on the side away from the origin."""
    for g in gnames:
        idx = [i for i, gg in enumerate(groups) if gg == g]
        mx = sum(xs[i] for i in idx) / len(idx)
        my = sum(ys[i] for i in idx) / len(idx)
        d = math.hypot(mx, my) or 1.0
        ux, uy = mx / d, my / d
        reach = max(xs[i] * ux + ys[i] * uy for i in idx)
        px, py = x(ux * reach), y(uy * reach)
        px, py = x(mx) + (px - x(mx)) * 0.55, y(my) + (py - y(my)) * 0.55
        w = sans_w(g, FONT_LABEL)
        px = min(max(px, x.r0 + w / 2 + 4), x.r1 - w / 2 - 4)
        role = color(g, None)
        ctx.add_overlay(halo(ctx, px, py, g, role=role, anchor="middle"))
        ctx.anchor(g, px, py - 6)
