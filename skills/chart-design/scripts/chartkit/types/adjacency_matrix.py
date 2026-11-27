"""Adjacency matrix: one row and one column per node; a shaded cell is a link, darker for more weight."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, SpecError
from ._rel_graph import link_key, parse_graph
from ._rel_keys import Classes, key_width, ramp_key
from ._rel_tree import gutter_callouts

META = {
    "slug": "adjacency-matrix",
    "name": "Adjacency matrix",
    "family": "network",
    "encoding": "position (row × column) + color lightness for weight",
    "best_for": "Dense networks (15–80 nodes) where a node-link drawing would be a hairball: team communication, co-occurrence, trade",
    "read": "Each row and column is a node; the cell where they cross is shaded by the weight of their link, blank if none. Outlined squares on the diagonal are groups; dark cells outside them are links between groups.",
    "why": "Every possible link gets its own cell, so nothing overlaps however dense the network is, and sorting by group turns communities into visible blocks.",
    "watch": "Row order makes or breaks it: sort by group or cluster, never alphabetically. Paths through several nodes are hard to trace; use a network graph for that.",
}


def render(ctx) -> None:
    slug = META["slug"]
    directed = bool(ctx.opt.get("directed", False))
    g = parse_graph(ctx, slug, directed=directed)
    strength = g.strength()
    groups = g.groups()
    order = ctx.opt.get("order", "group")
    nodes = list(g.nodes)
    if order in ("group", "strength"):
        gi = {grp: i for i, grp in enumerate(groups)}
        nodes.sort(key=lambda n: ((gi.get(n["group"], 0) if order == "group" else 0), -strength[n["id"]]))
    elif order != "data":
        raise SpecError(f"{slug}: options.order must be 'group', 'strength' or 'data'")
    n = len(nodes)
    if n < 3:
        raise SpecError(f"{slug}: needs at least 3 nodes")
    w = {}
    for lk in g.links:
        w[(lk["source"], lk["target"])] = lk["value"]
        if not directed:
            w[(lk["target"], lk["source"])] = lk["value"]
    vals = [v for v in w.values() if v > 0]
    if not vals:
        raise SpecError(f"{slug}: every link weight is zero")
    classes = Classes(ctx, [0.0, *vals], n=int(ctx.opt.get("classes", 5)), breaks=ctx.opt.get("breaks"), slug=slug)
    tick = ctx.tick_fmt(classes.step)

    lab_w = max(textlib.width(nd["label"], FONT_LABEL, "sans", 600) for nd in nodes)
    colored = 1 < len(groups) <= 6
    side_w = max([textlib.width(str(gp).upper(), FONT_AXIS_TITLE, "mono") * 1.12 for gp in groups] or [0]) + 24
    key_w = key_width(classes, tick, swatch_w=32)
    gutter = float(ctx.opt.get("callout_width", 200)) if ctx.spec.get("annotations") else 0
    top = 14 + lab_w * math.sin(math.radians(45)) + 10
    plot = ctx.plot_rect(left=24 + lab_w + 10, right=24 + side_w + 16 + gutter, top=max(top, 74), bottom=8)
    cell = min(plot.w / n, plot.h / n)
    mx, my = plot.x, plot.y
    pos = {nd["id"]: i for i, nd in enumerate(nodes)}
    focus = {f for f in ctx.focus if f in g.index} | {nd["id"] for nd in g.nodes if ctx.is_focus(nd["label"])}

    cells = [svg.el("rect", x=float(mx), y=float(my), width=float(cell * n), height=float(cell * n), fill=ctx.c("paper"),
                    stroke=ctx.c("rule-solid"), stroke_width=1)]
    texts = []
    for a in nodes:
        for b in nodes:
            i, j = pos[a["id"]], pos[b["id"]]
            x, y = mx + j * cell, my + i * cell
            if i == j:
                cells.append(svg.el("rect", x=float(x), y=float(y), width=float(cell), height=float(cell),
                                    fill=ctx.c("paper-2")))
                continue
            v = w.get((a["id"], b["id"]), 0)
            ctx.anchor(link_key(a["id"], b["id"]), x + cell / 2, y + cell / 2)
            if v <= 0:
                continue
            fill = classes(v)
            cells.append(svg.el("rect", svg.title(f"{a['label']} → {b['label']}: {ctx.fmt(v)}" if directed
                                                  else f"{a['label']} — {b['label']}: {ctx.fmt(v)}"),
                                x=float(x), y=float(y), width=float(cell), height=float(cell), fill=fill,
                                data_v=f"{v:g}"))
            if cell >= 24 and ctx.opt.get("values", True):
                s = ctx.fmt(v)
                if textlib.width(s, 10, "mono") <= cell - 4:
                    texts.append(ctx.mono(x + cell / 2, y + cell / 2 + 3.5, s, size=10, role=ctx.text_on(fill),
                                          anchor="middle", weight=500))
    grid = []
    for k in range(1, n):
        grid.append(svg.el("line", x1=float(mx + k * cell), x2=float(mx + k * cell), y1=float(my), y2=float(my + n * cell),
                           stroke=ctx.c("rule"), stroke_width=1))
        grid.append(svg.el("line", x1=float(mx), x2=float(mx + n * cell), y1=float(my + k * cell), y2=float(my + k * cell),
                           stroke=ctx.c("rule"), stroke_width=1))
    ctx.add(svg.g(cells, class_="cells"), svg.g(grid, class_="grid"))

    # group blocks on the diagonal + bracket labels on the right
    deco = []
    if groups:
        for gi_, grp in enumerate(groups):
            idxs = [pos[nd["id"]] for nd in nodes if nd["group"] == grp]
            if not idxs:
                continue
            i0, i1 = min(idxs), max(idxs) + 1
            deco.append(svg.el("rect", x=float(mx + i0 * cell), y=float(my + i0 * cell), width=float((i1 - i0) * cell),
                               height=float((i1 - i0) * cell), fill="none", stroke=ctx.c("ink"), stroke_width=1.5))
            bx = mx + n * cell + 10
            color = ctx.series(gi_) if colored else ctx.c("rule-solid")
            deco.append(svg.el("line", x1=float(bx), x2=float(bx), y1=float(my + i0 * cell + 2), y2=float(my + i1 * cell - 2),
                               stroke=color, stroke_width=3))
            deco.append(ctx.label(bx + 8, my + (i0 + i1) / 2 * cell + 3.5, str(grp).upper(), size=FONT_AXIS_TITLE,
                                  role="soft", weight=500, family="mono", letter_spacing="0.1em"))
    if focus:
        for fid in focus:
            i = pos[fid]
            deco.append(svg.el("rect", x=float(mx), y=float(my + i * cell), width=float(n * cell), height=float(cell),
                               fill="none", stroke=ctx.c("accent"), stroke_width=2))
            deco.append(svg.el("rect", x=float(mx + i * cell), y=float(my), width=float(cell), height=float(n * cell),
                               fill="none", stroke=ctx.c("accent"), stroke_width=2))
    ctx.add(svg.g(deco, class_="groups"))
    labels = []
    for nd in nodes:
        i = pos[nd["id"]]
        f = nd["id"] in focus
        role = "accent" if f else "ink"
        labels.append(ctx.label(mx - 8, my + (i + 0.5) * cell + 4, nd["label"], size=FONT_LABEL, role=role,
                                anchor="end", weight=600 if f else 500))
        cx = mx + (i + 0.5) * cell
        labels.append(ctx.label(cx - 3, my - 8, nd["label"], size=FONT_LABEL, role=role, weight=600 if f else 500,
                                transform=f"rotate(-45 {svg.num(cx - 3)} {svg.num(my - 8)})"))
        for key in {nd["id"], nd["label"]}:
            ctx.anchor(key, mx + n * cell, my + (i + 0.5) * cell)
    ctx.add_overlay(*texts, *labels)
    # key in the top-right corner, clear of the rotated column labels and the group brackets
    kx = max(mx + n * cell + 10, mx + (n - 0.5) * cell + lab_w * math.cos(math.radians(45)) + 16)
    kx = min(kx, ctx.W - 24 - key_w)
    title = ctx.opt.get("key_title") or ctx.spec.get("units") or "link weight"
    ramp_key(ctx, kx, 22, classes, title, tick, swatch_w=32)
    gutter_callouts(ctx, mx + n * cell + 10 + side_w + 14)
