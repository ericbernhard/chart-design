"""Treemap: nested rectangles, AREA ∝ value (squarified layout, no padding so areas stay exact)."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, FONT_VALUE
from ._rel_tree import fit_lines, gutter_callouts, parse_tree, sort_tree, squarify

META = {
    "slug": "treemap",
    "name": "Treemap",
    "family": "hierarchy",
    "encoding": "area (nested rectangles)",
    "best_for": "Part-to-whole across a two-level hierarchy with many leaves: spend by area and service, files by folder",
    "read": "Each rectangle's area is its value; rectangles of one color belong to the same group, outlined together. The biggest tiles sit top-left.",
    "why": "A treemap fits dozens of parts and their grouping into one rectangle, so both 'which group is biggest' and 'which item inside it' read at a glance.",
    "watch": "Area is a low-precision encoding (Cleveland rank 5); readers can't compare two distant tiles accurately. Pair with a sorted bar chart when exact rank matters.",
}


def _layout(node, x, y, w, h, out):
    node.rect = (x, y, w, h)  # type: ignore[attr-defined]
    if node.leaf:
        out.append(node)
        return
    rects = squarify([c.value for c in node.children], x, y, w, h)
    for c, (cx, cy, cw, ch) in zip(node.children, rects):
        _layout(c, cx, cy, cw, ch, out)


def render(ctx) -> None:
    slug = META["slug"]
    root = parse_tree(ctx, slug)
    sort_tree(root, ctx.opt.get("sort", "desc"))
    right = 24 + (float(ctx.opt.get("callout_width", 230)) if ctx.spec.get("annotations") else 0)
    plot = ctx.plot_rect(left=24, right=right, top=8, bottom=8)
    leaves = []
    _layout(root, plot.x, plot.y, plot.w, plot.h, leaves)
    groups = root.children
    by_group = len(groups) <= 6 and ctx.opt.get("color", "group") == "group" and any(not g.leaf for g in groups)
    has_focus = bool(ctx.focus)

    def fill_for(n):
        if ctx.is_focus(n.name) or ctx.is_focus(n.key):
            return ctx.c("accent")
        if by_group:
            return ctx.alpha(f"series-{n.group + 1}", 0.62 if has_focus else 1.0)
        return ctx.alpha("muted", 0.85)

    tiles, labels = [], []
    for n in leaves:
        x, y, w, h = n.rect
        fill = fill_for(n)
        share = n.value / root.value
        path = " / ".join(a.name for a in reversed(list(n.ancestors())) if a.parent is not None)
        tiles.append(svg.el("rect", svg.title(f"{path}: {ctx.fmt(n.value)} ({share * 100:.1f}% of total)"),
                            x=float(x), y=float(y), width=float(w), height=float(h), fill=fill,
                            stroke=ctx.c("paper"), stroke_width=1, **ctx.area_attrs(n.value, "value")))
        for key in {n.name, n.key}:
            ctx.anchor(key, x + w / 2, y + h / 2)
    # group outlines: thick paper strokes separate groups without stealing area
    outlines = [svg.el("rect", x=float(g.rect[0]), y=float(g.rect[1]), width=float(g.rect[2]), height=float(g.rect[3]),
                       fill="none", stroke=ctx.c("paper"), stroke_width=3) for g in groups if not g.leaf]
    ctx.add(svg.g(tiles, class_="tiles"), svg.g(outlines, class_="groups"))

    # labels: group name (mono caps) in its top-left tile, then leaf name + value where they fit
    group_first = {}
    for g in groups:
        if not g.leaf:
            first = g.leaves()[0]
            group_first[id(first)] = g
            ctx.anchor(g.name, g.rect[0] + g.rect[2] / 2, g.rect[1] + g.rect[3] / 2)
    pad = 7
    for n in leaves:
        x, y, w, h = n.rect
        role = ctx.text_on(fill_for(n))
        ty = y + pad
        g = group_first.get(id(n))
        if g is not None:
            gl = g.name.upper()
            glab = f"{gl}  {g.value / root.value * 100:.0f}%"
            if textlib.width(glab, FONT_AXIS_TITLE, "mono") * 1.12 > w - 2 * pad:
                glab = gl
            if textlib.width(glab, FONT_AXIS_TITLE, "mono") * 1.12 <= w - 2 * pad and h >= 22:
                labels.append(ctx.label(x + pad, ty + FONT_AXIS_TITLE, glab, size=FONT_AXIS_TITLE, role=role,
                                        weight=500, family="mono", letter_spacing="0.12em"))
                ty += FONT_AXIS_TITLE + 6
        name_w = w - 2 * pad
        if name_w < 26 or (ty - y) + FONT_LABEL + 4 > h:
            continue
        room = int((h - (ty - y) - FONT_VALUE - 6) // (FONT_LABEL + 3))
        lines = fit_lines(n.name, name_w, max(1, min(2, room)), FONT_LABEL)
        if not lines or (lines[0].endswith("…") and len(lines[0]) < 5):
            continue
        for ln in lines:
            if (ty - y) + FONT_LABEL + 4 > h:
                break
            labels.append(ctx.label(x + pad, ty + FONT_LABEL, ln, size=FONT_LABEL, role=role))
            ty += FONT_LABEL + 3
        ty += 1
        val = ctx.fmt(n.value)
        if (ty - y) + FONT_VALUE + 2 <= h and textlib.width(val, FONT_VALUE, "mono") <= name_w:
            labels.append(ctx.mono(x + pad, ty + FONT_VALUE, val, size=FONT_VALUE, role=role, weight=500))
    ctx.add_overlay(*labels)
    gutter_callouts(ctx, plot.x1 + 18)
