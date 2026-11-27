"""Icicle: a rectangular partition. Depth runs left to right; each node's HEIGHT ∝ value."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE
from ..scales import Linear
from ._rel_tree import depth_fill, fit_lines, gutter_callouts, parse_tree, sort_tree

META = {
    "slug": "icicle",
    "name": "Icicle chart",
    "family": "hierarchy",
    "encoding": "length (stacked along one axis, by depth)",
    "best_for": "A hierarchy three or more levels deep where both the structure and each node's share matter: budgets, org cost, file trees",
    "read": "Read left to right, from the whole to its parts. Each bar's height is its value, and every bar's children stack exactly within its height.",
    "why": "It is the rectangular sunburst: lengths on a common axis are easier to compare than arcs, and labels run horizontally, so deep trees stay readable.",
    "watch": "Small leaves become slivers too thin to label; values live in tooltips. Past four or five levels, prune or aggregate the tail.",
}


def _place(node, y0: float, ys, out: list) -> None:
    node.geom = (y0, ys(node.value) - ys(0))
    out.append(node)
    y = y0
    for c in node.children:
        _place(c, y, ys, out)
        y += ys(c.value) - ys(0)


def render(ctx) -> None:
    slug = META["slug"]
    root = parse_tree(ctx, slug)
    sort_tree(root, ctx.opt.get("sort", "desc"))
    show_root = ctx.opt.get("show_root", True)
    right = 24 + (float(ctx.opt.get("callout_width", 220)) if ctx.spec.get("annotations") else 0)
    plot = ctx.plot_rect(left=24, right=right, top=8, bottom=8)
    levels = root.height + (1 if show_root else 0)
    col_w = plot.w / levels
    ys = Linear([0, root.value], [plot.y, plot.y1], nice_ticks=False)
    nodes: list = []
    _place(root, plot.y, ys, nodes)
    ctx.svg_attrs["baseline-zero"] = "true"
    rects, labels = [], []
    for n in nodes:
        if n.parent is None and not show_root:
            continue
        col = n.depth - (0 if show_root else 1)
        x = plot.x + col * col_w
        y, h = n.geom
        w = col_w if not (n.leaf and ctx.opt.get("extend_leaves", True)) else plot.x1 - x
        fill = ctx.c("paper-2") if n.parent is None else depth_fill(ctx, n, root)
        share = n.value / root.value
        path = " / ".join(a.name for a in reversed(list(n.ancestors())))
        rects.append(svg.el("rect", svg.title(f"{path}: {ctx.fmt(n.value)} ({share * 100:.1f}%)"),
                            x=float(x), y=float(y), width=float(w), height=float(h), fill=fill,
                            stroke=ctx.c("paper"), stroke_width=1.5, **ctx.len_attrs(n.value, "value", "y")))
        for key in {n.name, n.key}:
            ctx.anchor(key, x + col_w / 2, y + h / 2)
        role = ctx.text_on(fill)
        inner = w - 14
        if h < FONT_LABEL + 6 or inner < 30:
            continue
        val = f"{ctx.fmt(n.value)} · {share * 100:.0f}%"
        room = int((h - 8) // (FONT_LABEL + 3))
        want_val = h >= FONT_LABEL * 2 + 14
        lines = fit_lines(n.name, inner, max(1, min(2, room - (1 if want_val else 0))), FONT_LABEL)
        if not lines or (lines[0].endswith("…") and len(lines[0]) < 5):
            continue
        block = len(lines) * (FONT_LABEL + 3) + (FONT_VALUE + 4 if want_val else 0)
        ty = y + min(10, (h - block) / 2) + FONT_LABEL if h < 60 else y + 8 + FONT_LABEL
        for ln in lines:
            labels.append(ctx.label(x + 7, ty, ln, size=FONT_LABEL, role=role))
            ty += FONT_LABEL + 3
        if want_val and textlib.width(val, FONT_VALUE, "mono") <= inner:
            labels.append(ctx.mono(x + 7, ty + 1, val, size=FONT_VALUE, role=role, weight=500))
    ctx.add(svg.g(rects, class_="partition"))
    ctx.add_overlay(*labels)
    gutter_callouts(ctx, plot.x1 + 18)
