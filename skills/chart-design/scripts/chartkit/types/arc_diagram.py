"""Arc diagram: nodes on one line, links as arcs above it; arc width grows with link weight."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, SpecError
from ..scales import Point, Sqrt
from ._rel_graph import parse_graph

META = {
    "slug": "arc-diagram",
    "name": "Arc diagram",
    "family": "network",
    "encoding": "position on a line; arcs for links (width = weight)",
    "best_for": "A small network (≤ ~25 nodes) where node order matters: groups, sequence, or spotting the one hub every arc returns to",
    "read": "Nodes sit in order along the line, grouped by color; each arc joins two nodes, thicker for more weight. Many arcs landing on one node mark a hub; long arcs cross between groups.",
    "why": "With nodes on a line, labels never collide and groups stay contiguous, so links within and between groups are easier to read than in a tangled force layout.",
    "watch": "The picture depends on node order: sort by group, then by degree, and say so. Arc height reflects distance on the line, not strength; don't read meaning into tall arcs.",
}


def render(ctx) -> None:
    slug = META["slug"]
    g = parse_graph(ctx, slug)
    if len(g.nodes) > 40:
        raise SpecError(f"{slug}: {len(g.nodes)} nodes; an arc diagram stays readable to ~40. Use an adjacency matrix")
    strength = g.strength()
    groups = g.groups()
    order = ctx.opt.get("order", "group")
    nodes = list(g.nodes)
    if order in ("group", "strength"):
        gidx = {grp: i for i, grp in enumerate(groups)}
        nodes.sort(key=lambda n: ((gidx.get(n["group"], 0) if order == "group" else 0), -strength[n["id"]]))
    elif order != "data":
        raise SpecError(f"{slug}: options.order must be 'group', 'strength' or 'data'")
    colored = 1 < len(groups) <= 6
    plot = ctx.plot_rect(left=28, right=28, top=16, bottom=58 if colored else 34)
    xs = Point([n["id"] for n in nodes], [plot.x, plot.x1], padding=0.5)
    base = plot.y1
    span = max(abs(xs(lk["source"]) - xs(lk["target"])) for lk in g.links) / 2 or 1
    yk = min(1.0, (plot.h - 8) / span)  # flatten arcs only if the longest wouldn't fit
    vmax = max(lk["value"] for lk in g.links) or 1.0
    focus = {f for f in ctx.focus if f in g.index} | {n["id"] for n in g.nodes if ctx.is_focus(n["label"])}
    arcs = []
    for lk in sorted(g.links, key=lambda q: (q["source"] in focus or q["target"] in focus, q["value"])):
        x1, x2 = sorted((xs(lk["source"]), xs(lk["target"])))
        rx = (x2 - x1) / 2
        f = lk["source"] in focus or lk["target"] in focus
        a, b = g.node(lk["source"])["label"], g.node(lk["target"])["label"]
        d = f"M{svg.num(x1)},{svg.num(base)} A{svg.num(rx)},{svg.num(rx * yk)} 0 0 1 {svg.num(x2)},{svg.num(base)}"
        arcs.append(svg.el("path", svg.title(f"{a} — {b}: {ctx.fmt(lk['value'])}"), d=d, fill="none",
                           stroke=ctx.alpha("accent", 0.75) if f else ctx.alpha("muted", 0.4),
                           stroke_width=round(0.75 + 4.25 * lk["value"] / vmax, 2), data_v=f"{lk['value']:g}"))
    ctx.add(svg.g(arcs, class_="arcs"))
    rs = Sqrt(max(strength.values()) or 1, float(ctx.opt.get("max_radius", 9)))
    dots, labels = [], []
    step = xs.step if len(nodes) > 1 else plot.w
    for n in nodes:
        x = xs(n["id"])
        f = n["id"] in focus
        fill = ctx.c("accent") if f else (ctx.series(groups.index(n["group"])) if colored and n["group"] in groups
                                          else ctx.c("muted"))
        dots.append(svg.el("circle", svg.title(f"{n['label']}: total weight {ctx.fmt(strength[n['id']])}"),
                           cx=float(x), cy=float(base), r=float(rs(strength[n["id"]])), fill=fill,
                           stroke=ctx.c("paper"), stroke_width=1.5, **ctx.area_attrs(strength[n["id"]], "strength")))
        size = FONT_LABEL - 1
        lab = textlib.truncate(n["label"], step - 4, size)
        labels.append(ctx.label(x, base + 24, lab, size=size, role="accent" if f else "ink", anchor="middle",
                                weight=600 if f else 500))
        for key in {n["id"], n["label"]}:
            ctx.anchor(key, x, base - rs(strength[n["id"]]) - 4)
    ctx.add(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(base), y2=float(base),
                   stroke=ctx.c("rule-solid"), stroke_width=1))
    ctx.add(svg.g(dots, class_="nodes"))
    if colored:  # group brackets under the labels: direct labels, no legend
        for gi, grp in enumerate(groups):
            mem = [xs(n["id"]) for n in nodes if n["group"] == grp]
            if not mem:
                continue
            x0, x1 = min(mem) - step * 0.4, max(mem) + step * 0.4
            y = base + 36
            labels.append(svg.el("path", d=svg.path_d([(x0, y - 3), (x0, y), (x1, y), (x1, y - 3)]), fill="none",
                                 stroke=ctx.series(gi), stroke_width=2))
            text = textlib.truncate(str(grp).upper(), x1 - x0, FONT_AXIS_TITLE, "mono")
            labels.append(ctx.label((x0 + x1) / 2, y + 15, text, size=FONT_AXIS_TITLE, role="soft", weight=500,
                                    family="mono", anchor="middle", letter_spacing="0.1em"))
    ctx.add_overlay(*labels)
