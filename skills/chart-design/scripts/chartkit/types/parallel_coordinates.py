"""Parallel coordinates: one vertical axis per variable, one polyline per observation."""
from __future__ import annotations

from .. import svg
from ..ctx import FONT_LABEL, SpecError
from ..scales import Linear, Point
from ._cat_common import halo, sans_w, spread, wide_columns
from .. import text as textlib

META = {
    "slug": "parallel-coordinates",
    "name": "Parallel coordinates",
    "family": "correlation",
    "encoding": "position on parallel vertical axes (each with its own scale)",
    "best_for": "Comparing many observations across 3-8 numeric variables and spotting which group stands apart",
    "read": "Each vertical axis is one variable with its own scale; each line is one observation crossing every axis at its value. Lines that stay parallel between two axes mean those variables move together; lines that cross mean they move in opposite directions.",
    "why": "It is the one static chart that keeps every variable of every observation visible, so a group's profile and the trade-offs between neighbouring variables show at once.",
    "watch": "Only adjacent axes can be compared, so axis order changes what you see. Each axis has its own scale; never compare heights across axes. Past ~50 lines, grey them and highlight one group.",
}


def render(ctx) -> None:
    label_col = ctx.enc.get("label")
    group_col = ctx.enc.get("group")
    for ch, col in (("label", label_col), ("group", group_col)):
        if col is not None:
            ctx.field(ch)
    if ctx.enc.get("columns") is None:
        raise SpecError("parallel-coordinates: `encoding.columns` is required: list 3-8 numeric columns in axis order")
    cols, matrix = wide_columns(ctx, "parallel-coordinates", min_cols=3, max_cols=8)
    n = len(matrix[0])
    labels = [str(r.get(label_col, i + 1)) for i, r in enumerate(ctx.data)] if label_col else [str(i + 1) for i in range(n)]
    groups = [str(r.get(group_col)) for r in ctx.data] if group_col else [""] * n
    gnames = list(dict.fromkeys(groups))
    focus_groups = [g for g in gnames if ctx.is_focus(g)] if group_col else []
    focus_rows = [i for i in range(n) if ctx.is_focus(labels[i])]
    if group_col and len(gnames) > 6 and not (focus_groups or focus_rows):
        raise SpecError(f"parallel-coordinates: {len(gnames)} groups; the palette tells apart 6. Put one group in `focus`")
    invert = ctx.opt.get("invert", [])
    if not isinstance(invert, list) or any(c not in cols for c in invert):
        raise SpecError(f"parallel-coordinates: options.invert must list axis columns (have: {', '.join(cols)})")

    def color(g):
        if focus_groups or focus_rows:
            return ctx.c("accent") if g in focus_groups else ctx.c("muted")
        if group_col and len(gnames) > 1:
            return ctx.series(gnames.index(g))
        return ctx.c("muted")

    if focus_rows:
        right_names = [labels[i] for i in focus_rows]
    else:
        right_names = focus_groups or (gnames if group_col else [])
    right = 28 + max((sans_w(s, FONT_LABEL) for s in right_names), default=0) + float(ctx.opt.get("callout_space", 0))
    head_lines = {c: textlib.wrap(c, 130, FONT_LABEL, "sans", max_lines=2) for c in cols}
    top = 34 + 15 * (max(len(v) for v in head_lines.values()) - 1)
    # the first header is centered on the first axis: keep its left half inside the frame
    first_half = max(sans_w(ln, FONT_LABEL) for ln in head_lines[cols[0]]) / 2
    plot = ctx.plot_rect(left=max(56, first_half + 16), right=right, top=top + 12, bottom=30)
    xs = Point(cols, [plot.x, plot.x1], padding=0)
    zero = ctx.opt.get("zero", [])
    zero = cols if zero is True else zero
    if not isinstance(zero, list) or any(c not in cols for c in zero):
        raise SpecError(f"parallel-coordinates: options.zero must be true or list axis columns (have: {', '.join(cols)})")
    scales = {}
    for c, col in zip(cols, matrix):
        rng = [plot.y, plot.y1] if c in invert else [plot.y1, plot.y]
        scales[c] = Linear([min(col), max(col)], rng, count=4, zero=c in zero)
    ctx.svg_attrs["baseline-zero"] = "false"
    _axes(ctx, cols, xs, scales, plot, head_lines, invert)

    pts = [[(xs(c), scales[c](matrix[j][i])) for j, c in enumerate(cols)] for i in range(n)]
    hot = lambda i: groups[i] in focus_groups or i in focus_rows  # noqa: E731
    for i in sorted(range(n), key=hot):
        focal = hot(i)
        tip = f"{labels[i]}" + (f" ({groups[i]})" if group_col else "") + ": " + \
            "; ".join(f"{c} {matrix[j][i]:g}" for j, c in enumerate(cols))
        stroke = ctx.c("accent") if i in focus_rows else color(groups[i])
        ctx.add(svg.el("path", svg.title(tip), d=svg.path_d(pts[i]), fill="none", stroke=stroke,
                       stroke_width=2.25 if focal else 1.25, stroke_opacity=None if focal else 0.55,
                       stroke_linejoin="round"))
        ctx.anchor(labels[i], pts[i][-1][0], pts[i][-1][1])
    _end_labels(ctx, pts, labels, groups, gnames, focus_rows, group_col, color, plot)


def _axes(ctx, cols, xs, scales, plot, head_lines, invert) -> None:
    for c in cols:
        x = xs(c)
        s = scales[c]
        ctx.add(svg.el("line", x1=float(x), x2=float(x), y1=float(plot.y), y2=float(plot.y1),
                       stroke=ctx.c("rule-solid"), stroke_width=1))
        f = ctx.tick_fmt(s.step)
        for t in s.ticks():
            ty = s(t)
            ctx.add(svg.el("line", x1=float(x - 3), x2=float(x), y1=float(ty), y2=float(ty), stroke=ctx.c("rule-solid"),
                           stroke_width=1))
            ctx.add_overlay(halo(ctx, x - 6, ty + 4, f(t), size=10, role="muted", anchor="end", weight=400,
                                 family="mono"))
        lines = head_lines[c]
        y0 = plot.y - 14 - 15 * (len(lines) - 1)
        for k, ln in enumerate(lines):
            ctx.add(ctx.label(x, y0 + 15 * k, ln, anchor="middle", role="accent" if ctx.is_focus(c) else "ink"))
        if c in invert:
            ctx.add(ctx.mono(x, plot.y1 + 16, "inverted ↑ better", size=9, role="soft", anchor="middle"))
        ctx.anchor(c, x, y0 - 14)


def _end_labels(ctx, pts, labels, groups, gnames, focus_rows, group_col, color, plot) -> None:
    """Direct labels at the right end: focal rows by name, otherwise one label per group at its median end."""
    items = []
    if focus_rows:
        items = [(labels[i], pts[i][-1][1], "accent") for i in focus_rows]
    elif group_col:
        # with a focal group the rest share one grey, so only the focal group gets a name
        for g in ([g for g in gnames if ctx.is_focus(g)] or gnames):
            ends = sorted(p[-1][1] for p, gg in zip(pts, groups) if gg == g)
            items.append((g, ends[len(ends) // 2], color(g)))
    if not items:
        return
    ys = spread([(k, y) for k, y, _ in items], 16, plot.y + 4, plot.y1)
    x = plot.x1 + 10
    for k, y, role in items:
        ctx.add_overlay(halo(ctx, x, ys[k] + 4, k, role=role))
        if abs(ys[k] - y) > 3:
            ctx.add(svg.el("line", x1=float(plot.x1 + 2), x2=float(x - 3), y1=float(y), y2=float(ys[k]),
                           stroke=ctx.c("rule-solid"), stroke_width=1))
        ctx.anchor(k, x + sans_w(k, FONT_LABEL) + 6, ys[k])
