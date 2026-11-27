"""Sunburst: a radial partition. Rings are depth; each arc's ANGLE ∝ value (shares of the whole)."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE
from ._rel_tree import depth_fill, gutter_callouts, parse_tree, sort_tree

META = {
    "slug": "sunburst",
    "name": "Sunburst",
    "family": "hierarchy",
    "encoding": "angle (concentric rings by depth)",
    "best_for": "Showing how a whole breaks down through two or three levels when the top-level split is the headline",
    "read": "The center is the whole. Each ring outward is one level deeper; an arc's angle is its share of the whole, and children sit directly outside their parent.",
    "why": "The radial layout keeps every branch next to its parent, so 'what is this made of' reads as one outward glance from any slice.",
    "watch": "Outer rings get more area for the same value, which inflates deep levels, and angle is less precise than length. For exact comparison use an icicle (same data, straight bars).",
    "size": "doc-inline",
}


def _sector_contains(cx, cy, r0, r1, a0, a1, px, py) -> bool:
    dx, dy = px - cx, py - cy
    r = math.hypot(dx, dy)
    if r < r0 or r > r1:
        return False
    a = math.atan2(dx, -dy) % (2 * math.pi)
    return a0 <= a <= a1


def render(ctx) -> None:
    slug = META["slug"]
    root = parse_tree(ctx, slug)
    sort_tree(root, ctx.opt.get("sort", "desc"))
    depth = root.height
    gutter = float(ctx.opt.get("callout_width", 230)) if ctx.spec.get("annotations") else 0
    plot = ctx.plot_rect(left=24, right=24 + gutter, top=10, bottom=10)
    R = min(plot.w, plot.h) / 2
    cx, cy = plot.x + plot.w / 2, plot.y + plot.h / 2
    hole = R * float(ctx.opt.get("hole", 0.26))
    ring = (R - hole) / depth
    total = root.value
    arcs, labels = [], []

    def place(node, a0):
        a = a0
        for c in node.children:
            sweep = 2 * math.pi * c.value / total
            c.geom = (a, a + sweep)
            place(c, a)
            a += sweep

    place(root, 0.0)
    for n in root.walk():
        if n.parent is None:
            continue
        a0, a1 = n.geom
        if a1 - a0 <= 1e-9:
            continue
        r0, r1 = hole + (n.depth - 1) * ring, hole + n.depth * ring
        fill = depth_fill(ctx, n, root)
        sweep_deg = math.degrees(a1 - a0)
        path = " / ".join(a.name for a in reversed(list(n.ancestors())) if a.parent is not None)
        d = svg.arc_path(cx, cy, r0, r1, a0, min(a1, a0 + 2 * math.pi - 1e-4))
        arcs.append(svg.el("path", svg.title(f"{path}: {ctx.fmt(n.value)} ({n.value / total * 100:.1f}%)"),
                           d=d, fill=fill, stroke=ctx.c("paper"), stroke_width=1.25, stroke_linejoin="round",
                           **ctx.angle_attrs(n.value, sweep_deg, f"ring-{n.depth}")))
        am, rm = (a0 + a1) / 2, (r0 + r1) / 2
        mx, my = cx + rm * math.sin(am), cy - rm * math.cos(am)
        # anchor on the arc's outer edge so a callout leader never crosses the arc's own label
        for key in {n.name, n.key}:
            ctx.anchor(key, cx + (r1 + 3) * math.sin(am), cy - (r1 + 3) * math.cos(am))
        role = ctx.text_on(fill)
        # 1) horizontal label (name + share) if its box sits inside the sector
        name = n.name
        share = f"{n.value / total * 100:.0f}%"
        nw = textlib.width(name, FONT_LABEL, "sans", 600)
        sw = textlib.width(share, FONT_VALUE, "mono")
        bw, bh = max(nw, sw) + 4, FONT_LABEL + FONT_VALUE + 6
        corners = [(mx - bw / 2, my - bh / 2), (mx + bw / 2, my - bh / 2), (mx - bw / 2, my + bh / 2),
                   (mx + bw / 2, my + bh / 2), (mx, my - bh / 2), (mx, my + bh / 2)]
        if all(_sector_contains(cx, cy, r0 + 2, r1 - 2, a0, a1, px, py) for px, py in corners):
            labels.append(ctx.label(mx, my - 1, name, size=FONT_LABEL, role=role, anchor="middle"))
            labels.append(ctx.mono(mx, my + FONT_VALUE + 1, share, size=FONT_VALUE, role=role, anchor="middle",
                                   weight=500))
            continue
        # 2) name alone, horizontal
        bw1, bh1 = nw + 4, FONT_LABEL + 2
        corners = [(mx - bw1 / 2, my - bh1 / 2), (mx + bw1 / 2, my - bh1 / 2), (mx - bw1 / 2, my + bh1 / 2),
                   (mx + bw1 / 2, my + bh1 / 2)]
        if all(_sector_contains(cx, cy, r0 + 2, r1 - 2, a0, a1, px, py) for px, py in corners):
            labels.append(ctx.label(mx, my + FONT_LABEL * 0.36, name, size=FONT_LABEL, role=role, anchor="middle"))
            continue
        # 3) radial label along the ring when the arc is thick enough at mid-radius
        size = FONT_LABEL - 1
        arc_len = rm * (a1 - a0)
        txt = textlib.truncate(name, ring - 10, size)
        if arc_len >= size + 4 and not (txt.endswith("…") and len(txt) < 5):
            deg = math.degrees(am)
            rot = deg - 90 if deg <= 180 else deg + 90
            labels.append(ctx.label(mx, my + size * 0.36, txt, size=size, role=role, anchor="middle",
                                    transform=f"rotate({rot:.1f} {svg.num(mx)} {svg.num(my)})"))
    ctx.add(svg.g(arcs, class_="arcs"))
    ctx.add_overlay(*labels)
    # center: the whole
    ctx.add_overlay(ctx.mono(cx, cy - 2, ctx.fmt(total), size=FONT_LABEL + 2, role="ink", anchor="middle", weight=500))
    root_lab = textlib.truncate(root.name, 2 * hole - 12, FONT_VALUE)
    ctx.add_overlay(ctx.label(cx, cy + 14, root_lab, size=FONT_VALUE, role="soft", anchor="middle", weight=500))
    ctx.anchor(root.name, cx, cy)
    gutter_callouts(ctx, cx + R + 22)
