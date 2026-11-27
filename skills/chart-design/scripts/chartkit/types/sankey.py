"""Sankey: flows between stages. Node height and link width are both ∝ flow on one shared scale."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ._rel_graph import link_key, parse_graph
from ._rel_tree import gutter_callouts

META = {
    "slug": "sankey",
    "name": "Sankey diagram",
    "family": "flow",
    "encoding": "width (bands between stages)",
    "best_for": "How a quantity splits and recombines through stages: funnels, budgets, energy, patient pathways",
    "read": "Stages run left to right. Each band's thickness is the amount flowing along it, and every node is as tall as the flow through it, so the bands into a node add up to its height.",
    "why": "It keeps the whole quantity on screen at every stage, so where it splits, merges and leaks is visible as continuous paths rather than separate tables.",
    "watch": "Crossing bands make it hard to follow; keep stages few and order nodes to minimise crossings. If the message is only where things ended up, a stacked bar of the final stage is clearer.",
}

NODE_W = 14


def _layers(g, slug):
    out_links = {n["id"]: [] for n in g.nodes}
    in_deg = {n["id"]: 0 for n in g.nodes}
    for lk in g.links:
        out_links[lk["source"]].append(lk)
        in_deg[lk["target"]] += 1
    layer = {nid: 0 for nid in in_deg}
    queue = [n["id"] for n in g.nodes if in_deg[n["id"]] == 0]
    seen = 0
    deg = dict(in_deg)
    while queue:
        nid = queue.pop(0)
        seen += 1
        for lk in out_links[nid]:
            t = lk["target"]
            layer[t] = max(layer[t], layer[nid] + 1)
            deg[t] -= 1
            if deg[t] == 0:
                queue.append(t)
    if seen != len(g.nodes):
        raise SpecError(f"{slug}: the links form a cycle; a Sankey needs flows that only move forward")
    last = max(layer.values())
    for nid, lks in out_links.items():  # justify: sinks go to the last stage
        if not lks:
            layer[nid] = last
    return layer, last


def render(ctx) -> None:
    slug = META["slug"]
    g = parse_graph(ctx, slug, directed=True)
    layer, last = _layers(g, slug)
    if last < 1:
        raise SpecError(f"{slug}: needs at least two stages")
    inflow = {n["id"]: 0.0 for n in g.nodes}
    outflow = {n["id"]: 0.0 for n in g.nodes}
    for lk in g.links:
        outflow[lk["source"]] += lk["value"]
        inflow[lk["target"]] += lk["value"]
    val = {nid: max(inflow[nid], outflow[nid]) for nid in inflow}
    if any(v <= 0 for v in val.values()):
        bad = next(nid for nid, v in val.items() if v <= 0)
        raise SpecError(f"{slug}: node {bad!r} carries no flow")
    cols = [[n["id"] for n in g.nodes if layer[n["id"]] == i] for i in range(last + 1)]

    def lab_w(ids):
        return max((max(textlib.width(g.node(i)["label"], FONT_LABEL, "sans", 600),
                        textlib.width(ctx.fmt(val[i]), FONT_VALUE, "mono")) for i in ids), default=0)

    left = 24 + lab_w(cols[0]) + 10
    gutter = float(ctx.opt.get("callout_width", 210)) if ctx.spec.get("annotations") else 0
    right = 24 + lab_w(cols[-1]) + 10 + gutter
    plot = ctx.plot_rect(left=left, right=right, top=14, bottom=10)
    gap = float(ctx.opt.get("node_gap", 18))
    k = min((plot.h - gap * (len(c) - 1)) / sum(val[i] for i in c) for c in cols)
    xstep = (plot.w - NODE_W) / last
    x0 = {nid: plot.x + layer[nid] * xstep for nid in layer}
    y0: dict[str, float] = {}

    def stack(col):
        total = sum(val[i] * k for i in col) + gap * (len(col) - 1)
        y = plot.y + (plot.h - total) / 2
        for i in col:
            y0[i] = y
            y += val[i] * k + gap

    for c in cols:
        stack(c)
    # crossing reduction: barycenter sweeps (deterministic, fixed count), keeping data order on ties
    order_index = {n["id"]: i for i, n in enumerate(g.nodes)}
    for _ in range(int(ctx.opt.get("iterations", 6))):
        for direction in (1, -1):
            rng = range(1, last + 1) if direction == 1 else range(last - 1, -1, -1)
            for li in rng:
                def bary(nid):
                    num = den = 0.0
                    for lk in g.links:
                        other = lk["source"] if lk["target"] == nid else lk["target"] if lk["source"] == nid else None
                        if other is None or layer[other] != li - direction:
                            continue
                        num += (y0[other] + val[other] * k / 2) * lk["value"]
                        den += lk["value"]
                    return (num / den) if den else y0[nid] + val[nid] * k / 2
                if ctx.opt.get("order", "auto") == "auto":
                    cols[li].sort(key=lambda nid: (bary(nid), order_index[nid]))
                stack(cols[li])

    # link slots: outgoing sorted by target position, incoming by source position
    out_y = dict(y0)
    in_y = dict(y0)
    links = sorted(g.links, key=lambda lk: (y0[lk["source"]], y0[lk["target"]]))
    geo = []
    for lk in sorted(links, key=lambda q: (q["source"], y0[q["target"]])):
        w = lk["value"] * k
        geo.append([lk, out_y[lk["source"]], w])
        out_y[lk["source"]] += w
    tgt_start = {}
    for lk in sorted(links, key=lambda q: (q["target"], y0[q["source"]])):
        tgt_start[(lk["source"], lk["target"])] = in_y[lk["target"]]
        in_y[lk["target"]] += lk["value"] * k

    focus_nodes = {f for f in ctx.focus if f in g.index}

    def focal(lk):
        return ctx.is_focus(link_key(lk["source"], lk["target"])) or \
            ctx.is_focus(link_key(g.node(lk["source"])["label"], g.node(lk["target"])["label"])) or \
            lk["source"] in focus_nodes or lk["target"] in focus_nodes

    bands = []
    for lk, sy, w in sorted(geo, key=lambda q: focal(q[0])):
        s, t = lk["source"], lk["target"]
        ty = tgt_start[(s, t)]
        xa, xb = x0[s] + NODE_W, x0[t]
        xm = (xa + xb) / 2
        d = (f"M{svg.num(xa)},{svg.num(sy)} C{svg.num(xm)},{svg.num(sy)} {svg.num(xm)},{svg.num(ty)} {svg.num(xb)},{svg.num(ty)} "
             f"L{svg.num(xb)},{svg.num(ty + w)} C{svg.num(xm)},{svg.num(ty + w)} {svg.num(xm)},{svg.num(sy + w)} "
             f"{svg.num(xa)},{svg.num(sy + w)} Z")
        f = focal(lk)
        sl, tl = g.node(s)["label"], g.node(t)["label"]
        bands.append(svg.el("path", svg.title(f"{sl} → {tl}: {ctx.fmt(lk['value'])}"), d=d,
                            fill=ctx.alpha("accent", 0.55) if f else ctx.alpha("muted", 0.22),
                            data_v=f"{lk['value']:g}", data_width=f"{w:.3f}"))
        for key in {link_key(s, t), link_key(sl, tl)}:
            ctx.anchor(key, xm, (sy + ty) / 2 + w / 2)
    ctx.add(svg.g(bands, class_="links"))
    rects, labels = [], []
    halo = dict(stroke=ctx.c("paper"), stroke_width=3, paint_order="stroke", stroke_linejoin="round")
    for nid in layer:
        n = g.node(nid)
        h = val[nid] * k
        f = nid in focus_nodes or ctx.is_focus(n["label"])
        rects.append(svg.el("rect", svg.title(f"{n['label']}: {ctx.fmt(val[nid])}"), x=float(x0[nid]), y=float(y0[nid]),
                            width=float(NODE_W), height=float(h), fill=ctx.c("accent") if f else ctx.c("ink"),
                            **ctx.len_attrs(val[nid], "flow", "y")))
        right_side = layer[nid] != 0
        tx = x0[nid] + NODE_W + 7 if right_side else x0[nid] - 7
        anchor = "start" if right_side else "end"
        cy = y0[nid] + h / 2
        if h + gap >= FONT_LABEL + FONT_VALUE + 6:  # room for name over value
            labels.append(ctx.label(tx, cy - 1, n["label"], size=FONT_LABEL,
                                    role="accent" if f else "ink", anchor=anchor, **halo))
            labels.append(ctx.mono(tx, cy + FONT_VALUE + 1, ctx.fmt(val[nid]), size=FONT_VALUE,
                                   role="accent" if f else "muted", anchor=anchor, weight=500, **halo))
        else:  # thin node: one line, "Name 12"
            txt = f"{n['label']}  {ctx.fmt(val[nid])}"
            labels.append(ctx.label(tx, cy + 4, txt, size=FONT_LABEL - 1, role="accent" if f else "ink",
                                    anchor=anchor, **halo))
        for key in {nid, n["label"]}:
            ctx.anchor(key, x0[nid] + NODE_W / 2, cy)
    ctx.add(svg.g(rects, class_="nodes"))
    ctx.add_overlay(*labels)
    ctx.svg_attrs["baseline-zero"] = "true"
    gutter_callouts(ctx, plot.x1 + right - gutter - 24 + 4)
