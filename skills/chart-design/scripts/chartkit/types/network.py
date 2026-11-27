"""Network: force-directed node-link diagram (seeded, fixed iterations, so the same spec → the same file)."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, SpecError
from ..scales import Sqrt
from ..stats import seeded
from ._rel_graph import LabelPlacer, parse_graph

META = {
    "slug": "network",
    "name": "Network graph",
    "family": "network",
    "encoding": "position (force layout); node area = total link weight",
    "best_for": "Who connects to whom: communities, bridges and hubs in collaboration, referral or dependency data",
    "read": "Each dot is a node, sized by the total weight of its links; lines are connections, heavier for more weight. Tightly knit groups pull together, and nodes that sit between groups are bridges.",
    "why": "A force layout turns a link list into a picture of structure: clusters, hubs and the few nodes that hold separate groups together become visible without any statistics.",
    "watch": "Distances and positions are not measurements; only connections are. Past ~60 nodes it becomes a hairball, so filter, aggregate or switch to an adjacency matrix.",
}


def _layout(g, iterations: int, seed: int, strength: dict) -> dict:
    rng = seeded(seed)
    n = len(g.nodes)
    groups = g.groups()
    gi = {grp: i for i, grp in enumerate(groups)}
    pos = {}
    for i, node in enumerate(g.nodes):
        if groups:
            base = 2 * math.pi * gi.get(node.get("group"), 0) / max(1, len(groups))
            ang = base + rng.uniform(-0.6, 0.6)
            rad = 0.25 + rng.uniform(0, 0.15)
        else:
            ang, rad = 2 * math.pi * i / n, 0.3
        pos[node["id"]] = [0.5 + rad * math.cos(ang), 0.5 + rad * math.sin(ang)]
    k = math.sqrt(1.0 / n) * 0.75
    vmax = max(lk["value"] for lk in g.links) or 1.0
    ids = [nd["id"] for nd in g.nodes]
    for it in range(iterations):
        temp = 0.08 * (1 - it / iterations) + 0.002
        disp = {nid: [0.0, 0.0] for nid in ids}
        for a in range(n):
            pa = pos[ids[a]]
            for b in range(a + 1, n):
                pb = pos[ids[b]]
                dx, dy = pa[0] - pb[0], pa[1] - pb[1]
                d2 = dx * dx + dy * dy + 1e-6
                f = k * k / d2
                disp[ids[a]][0] += dx * f
                disp[ids[a]][1] += dy * f
                disp[ids[b]][0] -= dx * f
                disp[ids[b]][1] -= dy * f
        for lk in g.links:
            ps, pt = pos[lk["source"]], pos[lk["target"]]
            dx, dy = ps[0] - pt[0], ps[1] - pt[1]
            d = math.sqrt(dx * dx + dy * dy) + 1e-6
            f = d / k * (0.4 + 0.6 * lk["value"] / vmax)
            disp[lk["source"]][0] -= dx * f
            disp[lk["source"]][1] -= dy * f
            disp[lk["target"]][0] += dx * f
            disp[lk["target"]][1] += dy * f
        for nid in ids:
            p = pos[nid]
            disp[nid][0] += (0.5 - p[0]) * 0.6
            disp[nid][1] += (0.5 - p[1]) * 0.6
            dx, dy = disp[nid]
            d = math.sqrt(dx * dx + dy * dy) + 1e-9
            step = min(d, temp)
            p[0] += dx / d * step
            p[1] += dy / d * step
    return pos


def render(ctx) -> None:
    slug = META["slug"]
    g = parse_graph(ctx, slug)
    if len(g.nodes) < 3:
        raise SpecError(f"{slug}: needs at least 3 nodes")
    strength = g.strength()
    pos = _layout(g, int(ctx.opt.get("iterations", 400)), int(ctx.opt.get("seed", 7)), strength)
    groups = g.groups()
    colored = 1 < len(groups) <= 6
    plot = ctx.plot_rect(left=24, right=24, top=12, bottom=8)
    rmax = float(ctx.opt.get("max_radius", 15))
    rs = Sqrt(max(strength.values()) or 1, rmax)
    margin = rmax + 70  # room for labels at the edge
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    sx = (plot.w - 2 * margin) / ((max(xs) - min(xs)) or 1)
    sy = (plot.h - 2 * (rmax + 24)) / ((max(ys) - min(ys)) or 1)
    s = min(sx, sy * 1.6)
    s_y = min(sy, s)
    cxm, cym = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    P = {nid: (plot.cx + (p[0] - cxm) * s, plot.cy + (p[1] - cym) * s_y) for nid, p in pos.items()}
    focus = {f for f in ctx.focus if f in g.index} | {n["id"] for n in g.nodes if ctx.is_focus(n["label"])}
    vmax = max(lk["value"] for lk in g.links) or 1.0

    def node_fill(n):
        if n["id"] in focus:
            return ctx.c("accent")
        if colored:
            return ctx.series(groups.index(n["group"])) if n["group"] in groups else ctx.c("muted")
        return ctx.c("muted")

    edges = []
    for lk in sorted(g.links, key=lambda q: (q["source"] in focus or q["target"] in focus, q["value"])):
        (x1, y1), (x2, y2) = P[lk["source"]], P[lk["target"]]
        f = lk["source"] in focus or lk["target"] in focus
        a, b = g.node(lk["source"])["label"], g.node(lk["target"])["label"]
        edges.append(svg.el("line", svg.title(f"{a} — {b}: {ctx.fmt(lk['value'])}"), x1=float(x1), y1=float(y1),
                            x2=float(x2), y2=float(y2),
                            stroke=ctx.alpha("accent", 0.7) if f else ctx.alpha("muted", 0.35),
                            stroke_width=round(0.75 + 2.75 * lk["value"] / vmax, 2), stroke_linecap="round",
                            data_v=f"{lk['value']:g}"))
    ctx.add(svg.g(edges, class_="edges"))
    dots = []
    for n in sorted(g.nodes, key=lambda q: q["id"] in focus):
        x, y = P[n["id"]]
        r = rs(strength[n["id"]])
        dots.append(svg.el("circle", svg.title(f"{n['label']}" + (f" ({n['group']})" if n["group"] else "")
                                               + f": link weight {ctx.fmt(strength[n['id']])}"),
                           cx=float(x), cy=float(y), r=float(r), fill=node_fill(n), stroke=ctx.c("paper"),
                           stroke_width=1.5, **ctx.area_attrs(strength[n["id"]], "strength")))
        for key in {n["id"], n["label"]}:
            ctx.anchor(key, x, y)
    ctx.add(svg.g(dots, class_="nodes"))

    obstacles = [(P[n["id"]][0] - rs(strength[n["id"]]), P[n["id"]][1] - rs(strength[n["id"]]),
                  P[n["id"]][0] + rs(strength[n["id"]]), P[n["id"]][1] + rs(strength[n["id"]])) for n in g.nodes]
    placer = LabelPlacer((4, 4, ctx.W - 4, plot.y1), obstacles=obstacles)
    halo = dict(stroke=ctx.c("paper"), stroke_width=3, paint_order="stroke", stroke_linejoin="round")
    out = []
    # group labels first: mono caps with a color key dot, beside the group's bounding box
    legend_fallback = False
    if colored:
        for gi_, grp in enumerate(groups):
            mem = [P[n["id"]] for n in g.nodes if n["group"] == grp]
            gx0, gx1 = min(p[0] for p in mem), max(p[0] for p in mem)
            gy0, gy1 = min(p[1] for p in mem), max(p[1] for p in mem)
            text = str(grp).upper()
            tw = textlib.width(text, FONT_AXIS_TITLE, "mono") * 1.14 + 14
            gcx = (gx0 + gx1) / 2
            cands = [(gcx - tw / 2, gy0 - rmax - 22, gcx + tw / 2, gy0 - rmax - 8),
                     (gcx - tw / 2, gy1 + rmax + 8, gcx + tw / 2, gy1 + rmax + 22),
                     (gx1 + rmax + 10, (gy0 + gy1) / 2 - 7, gx1 + rmax + 10 + tw, (gy0 + gy1) / 2 + 7),
                     (gx0 - rmax - 10 - tw, (gy0 + gy1) / 2 - 7, gx0 - rmax - 10, (gy0 + gy1) / 2 + 7)]
            i = placer.try_place(cands)
            if i is None:
                legend_fallback = True
                continue
            bx0, by0, _, by1 = cands[i]
            out.append(svg.el("circle", cx=float(bx0 + 4), cy=float((by0 + by1) / 2), r=4, fill=ctx.series(gi_)))
            out.append(ctx.label(bx0 + 14, (by0 + by1) / 2 + 3.5, text, size=FONT_AXIS_TITLE, role="soft", weight=500,
                                 family="mono", letter_spacing="0.12em"))
        if legend_fallback:
            for gi_, grp in enumerate(groups):
                ctx.legend(str(grp), ctx.series(gi_), "dot")
    limit = ctx.opt.get("labels", "all")
    order = sorted(g.nodes, key=lambda q: (q["id"] not in focus, -strength[q["id"]]))
    shown = 0
    for n in order:
        if limit != "all" and shown >= int(limit) and n["id"] not in focus:
            break
        x, y = P[n["id"]]
        r = rs(strength[n["id"]])
        f = n["id"] in focus
        size = FONT_LABEL if f else FONT_LABEL - 1
        tw = textlib.width(n["label"], size, "sans", 600)
        h = size + 2
        cands = [(x + r + 4, y - h / 2, x + r + 4 + tw, y + h / 2), (x - r - 4 - tw, y - h / 2, x - r - 4, y + h / 2),
                 (x - tw / 2, y - r - 3 - h, x + tw / 2, y - r - 3), (x - tw / 2, y + r + 3, x + tw / 2, y + r + 3 + h)]
        i = placer.try_place(cands)
        if i is None:
            continue
        bx0, by0, bx1, by1 = cands[i]
        anchor = ("start", "end", "middle", "middle")[i]
        tx = bx0 if anchor == "start" else bx1 if anchor == "end" else (bx0 + bx1) / 2
        out.append(ctx.label(tx, by1 - 3, n["label"], size=size, role="accent" if f else "ink", anchor=anchor,
                             weight=600 if f else 500, **halo))
        shown += 1
    if legend_fallback:
        ctx.plot_rect(legend=True)
    ctx.add_overlay(*out)
