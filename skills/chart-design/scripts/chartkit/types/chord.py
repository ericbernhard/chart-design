"""Chord diagram (directed): groups on a ring, ANGLE ∝ flow in + out; ribbons join source and target."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ._rel_graph import link_key, parse_graph
from ._rel_tree import gutter_callouts

META = {
    "slug": "chord",
    "name": "Chord diagram",
    "family": "network",
    "encoding": "angle (arc length per group); ribbons for flows",
    "best_for": "Flows among a handful of groups (≤ 8) where both directions matter: transfers, migration, switching",
    "read": "Each outer arc is a group; its length is everything it sends plus everything it receives. A ribbon joins two groups, is as wide as its flow at both ends, and takes the color of the group it leaves.",
    "why": "It shows the whole matrix of exchanges in one figure, so the dominant pairs and the lopsided ones stand out without reading a table.",
    "watch": "Angles and ribbon widths are hard to compare precisely, and more than ~8 groups turns it into noise. Use an adjacency matrix or a Sankey when exact values or stages matter.",
    "size": "doc-inline",
}


def _pt(cx, cy, r, a):
    return cx + r * math.sin(a), cy - r * math.cos(a)


def _ribbon(cx, cy, r, s0, s1, t0, t1) -> str:
    n = svg.num
    p = [_pt(cx, cy, r, a) for a in (s0, s1, t0, t1)]
    ls = 1 if s1 - s0 > math.pi else 0
    lt = 1 if t1 - t0 > math.pi else 0
    return (f"M{n(p[0][0])},{n(p[0][1])} A{n(r)},{n(r)} 0 {ls} 1 {n(p[1][0])},{n(p[1][1])} "
            f"Q{n(cx)},{n(cy)} {n(p[2][0])},{n(p[2][1])} A{n(r)},{n(r)} 0 {lt} 1 {n(p[3][0])},{n(p[3][1])} "
            f"Q{n(cx)},{n(cy)} {n(p[0][0])},{n(p[0][1])} Z")


def render(ctx) -> None:
    slug = META["slug"]
    g = parse_graph(ctx, slug, directed=True)
    names = [n["id"] for n in g.nodes]
    k = len(names)
    if k > 12:
        raise SpecError(f"{slug}: {k} groups; a chord diagram reads to ~8. Use an adjacency matrix")
    idx = {nid: i for i, nid in enumerate(names)}
    m = [[0.0] * k for _ in range(k)]
    for lk in g.links:
        m[idx[lk["source"]]][idx[lk["target"]]] += lk["value"]
    tot = [sum(m[i]) + sum(m[j][i] for j in range(k)) for i in range(k)]
    grand = sum(tot)
    if grand <= 0:
        raise SpecError(f"{slug}: every flow is zero")
    pad = float(ctx.opt.get("pad_angle", 0.035))
    avail = 2 * math.pi - pad * k
    unit = avail / grand
    gutter = float(ctx.opt.get("callout_width", 220)) if ctx.spec.get("annotations") else 0
    lab_w = max(textlib.width(n["label"], FONT_LABEL, "sans", 600) for n in g.nodes) + 16
    plot = ctx.plot_rect(left=24, right=24 + gutter, top=12, bottom=12)
    R = min(plot.h / 2 - 22, plot.w / 2 - lab_w)
    cx, cy = plot.x + plot.w / 2, plot.y + plot.h / 2
    thick = max(10.0, R * 0.06)
    r_in = R - thick - 3
    focus = {f for f in ctx.focus if f in idx} | {n["id"] for n in g.nodes if ctx.is_focus(n["label"])}
    colored = k <= 6

    def gcol(i):
        if names[i] in focus:
            return ctx.c("accent")
        return ctx.series(i) if colored else ctx.c("muted")

    # group arcs; inside each, one slot pair (out, in) per partner, ordered so the partner furthest
    # counter-clockwise comes first and the nearest clockwise neighbor last: ribbons don't twist
    starts, out_slot, in_slot = [], {}, {}
    a = 0.0
    for i in range(k):
        starts.append(a)
        s = a
        for j in sorted((j for j in range(k) if j != i), key=lambda j: -((j - i) % k)):
            if m[i][j]:
                out_slot[(i, j)] = (s, s + m[i][j] * unit)
                s += m[i][j] * unit
            if m[j][i]:
                in_slot[(j, i)] = (s, s + m[j][i] * unit)
                s += m[j][i] * unit
        a += tot[i] * unit + pad
    ribbons = []
    order = sorted(out_slot, key=lambda ij: (names[ij[0]] in focus or names[ij[1]] in focus
                                             or ctx.is_focus(link_key(names[ij[0]], names[ij[1]])), m[ij[0]][ij[1]]))
    for i, j in order:
        s0, s1 = out_slot[(i, j)]
        t0, t1 = in_slot[(i, j)]
        f = names[i] in focus or names[j] in focus or ctx.is_focus(link_key(names[i], names[j])) or \
            ctx.is_focus(link_key(g.node(names[i])["label"], g.node(names[j])["label"]))
        if ctx.focus:
            fill = ctx.alpha("accent", 0.6) if f else ctx.alpha("muted", 0.16)
        else:
            fill = ctx.alpha(f"series-{i + 1}", 0.55) if colored else ctx.alpha("muted", 0.35)
        a_lab, b_lab = g.node(names[i])["label"], g.node(names[j])["label"]
        ribbons.append(svg.el("path", svg.title(f"{a_lab} → {b_lab}: {ctx.fmt(m[i][j])}"),
                              d=_ribbon(cx, cy, r_in, s0, s1, t0, t1), fill=fill, stroke=ctx.c("paper"), stroke_width=0.5,
                              **ctx.angle_attrs(m[i][j], math.degrees(s1 - s0), "ribbons")))
        # anchor: middle of the ribbon (mean of its two quadratic edges' midpoints)
        ps0, ps1, pt0, pt1 = (_pt(cx, cy, r_in, q) for q in (s0, s1, t0, t1))
        mx = (0.25 * ps1[0] + 0.25 * pt0[0] + 0.25 * pt1[0] + 0.25 * ps0[0] + cx) / 2
        my = (0.25 * ps1[1] + 0.25 * pt0[1] + 0.25 * pt1[1] + 0.25 * ps0[1] + cy) / 2
        for key in {link_key(names[i], names[j]), link_key(a_lab, b_lab)}:
            ctx.anchor(key, mx, my)
    ctx.add(svg.g(ribbons, class_="ribbons"))
    arcs, labels = [], []
    halo = dict(stroke=ctx.c("paper"), stroke_width=3, paint_order="stroke", stroke_linejoin="round")
    for i in range(k):
        a0, a1 = starts[i], starts[i] + tot[i] * unit
        if a1 - a0 <= 0:
            continue
        node = g.node(names[i])
        out_v, in_v = sum(m[i]), sum(m[j][i] for j in range(k))
        arcs.append(svg.el("path", svg.title(f"{node['label']}: out {ctx.fmt(out_v)}, in {ctx.fmt(in_v)}"),
                           d=svg.arc_path(cx, cy, R - thick, R, a0, a1), fill=gcol(i),
                           **ctx.angle_attrs(tot[i], math.degrees(a1 - a0), "groups")))
        am = (a0 + a1) / 2
        lx, ly = _pt(cx, cy, R + 10, am)
        anchor = "start" if math.sin(am) > 0.08 else "end" if math.sin(am) < -0.08 else "middle"
        dy = -math.cos(am) * 8  # push labels at the top up and at the bottom down
        role = "accent" if names[i] in focus else "ink"
        labels.append(ctx.label(lx, ly + dy, node["label"], size=FONT_LABEL, role=role, anchor=anchor, **halo))
        labels.append(ctx.mono(lx, ly + dy + FONT_VALUE + 2, f"out {ctx.fmt(out_v)} · in {ctx.fmt(in_v)}",
                               size=FONT_VALUE - 1, role="accent" if names[i] in focus else "muted", anchor=anchor,
                               **halo))
        for key in {names[i], node["label"]}:
            ctx.anchor(key, *_pt(cx, cy, R + 4, am))
    ctx.add(svg.g(arcs, class_="groups"))
    ctx.add_overlay(*labels)
    gutter_callouts(ctx, cx + R + lab_w + 30)
