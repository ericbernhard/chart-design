"""Dendrogram: hierarchical clustering drawn as a tree; branch height is merge distance."""
from __future__ import annotations

import math

from .. import axes, svg
from .. import text as textlib
from ..ctx import FONT_LABEL, SpecError
from ..scales import Linear
from ..stats import hclust, standardize
from ._rel_tree import gutter_callouts

META = {
    "slug": "dendrogram",
    "name": "Dendrogram",
    "family": "hierarchy",
    "encoding": "position (merge height on a distance axis)",
    "best_for": "Showing which items cluster together and how tightly: segments, similar products, related cities",
    "read": "Leaves are the items. Two branches join at the distance where they merge: the further right the join, the less alike the groups. Cut the tree at a distance to read off clusters.",
    "why": "It shows every level of grouping at once, so the reader sees both the clusters and how far apart they are, which a single cluster label hides.",
    "watch": "Leaf order within a branch is arbitrary (only the joins carry meaning), and two leaves that sit side by side may still be far apart. Standardize features first or the largest-unit column dominates.",
}


class _T:
    __slots__ = ("name", "height", "children", "y", "cluster")

    def __init__(self, name, height, children):
        self.name, self.height, self.children = name, height, children
        self.y = 0.0
        self.cluster = -1

    @property
    def leaf(self):
        return not self.children

    def leaves(self):
        if self.leaf:
            return [self]
        return [lf for c in self.children for lf in c.leaves()]


def _from_hclust(node) -> _T:
    if "children" not in node:
        return _T(node["name"], 0.0, [])
    return _T(None, node["height"], [_from_hclust(c) for c in node["children"]])


def _from_nested(obj, slug) -> _T:
    if not isinstance(obj, dict):
        raise SpecError(f"{slug}: each node of the nested `data` must be an object")
    kids = obj.get("children") or []
    if kids:
        if not isinstance(kids, list):
            raise SpecError(f"{slug}: `children` must be a list")
        return _T(obj.get("name"), obj.get("height"), [_from_nested(k, slug) for k in kids])
    if obj.get("name") in (None, ""):
        raise SpecError(f"{slug}: every leaf of the nested `data` needs a `name`")
    return _T(str(obj["name"]), 0.0, [])


def _fill_heights(n: _T) -> float:
    """Nested input without heights becomes a cladogram: height = 1 + tallest child."""
    if n.leaf:
        n.height = 0.0
        return 0.0
    hs = [_fill_heights(c) for c in n.children]
    if n.height is None:
        n.height = 1.0 + max(hs)
    else:
        try:
            n.height = float(n.height)
        except (TypeError, ValueError) as exc:
            raise SpecError(f"dendrogram: node height {n.height!r} is not a number") from exc
    return n.height


def _build(ctx, slug) -> tuple[_T, str]:
    if isinstance(ctx.data, dict):
        root = _from_nested(ctx.data, slug)
        _fill_heights(root)
        return root, "height"
    if not isinstance(ctx.data, list) or len(ctx.data) < 3:
        raise SpecError(f"{slug}: give at least 3 rows (one per item) with numeric feature columns, or a nested tree")
    label = ctx.field("label")
    feats = ctx.enc.get("features")
    if not isinstance(feats, list) or not feats:
        raise SpecError(f"{slug}: `encoding.features` must list the numeric columns to cluster on")
    cols = []
    for f in feats:
        if f not in ctx.data[0]:
            raise SpecError(f"{slug}: encoding.features column {f!r} is not in the data")
        try:
            cols.append([float(r[f]) for r in ctx.data])
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: feature column {f!r} has a non-numeric value") from exc
    if ctx.opt.get("standardize", True):
        cols = standardize(cols)
    names = [str(r[label]) for r in ctx.data]
    n = len(names)
    dist = [[math.sqrt(sum((cols[k][i] - cols[k][j]) ** 2 for k in range(len(cols)))) for j in range(n)]
            for i in range(n)]
    return _from_hclust(hclust(dist, names)), "Euclidean distance" + (" (standardized)" if ctx.opt.get("standardize", True) else "")


def _assign_clusters(n: _T, cut: float, counter: list) -> None:
    if n.height <= cut:
        stack = [n]
        while stack:
            m = stack.pop()
            m.cluster = counter[0]
            stack.extend(m.children)
        counter[0] += 1
        return
    for c in n.children:
        _assign_clusters(c, cut, counter)


def render(ctx) -> None:
    slug = META["slug"]
    root, axis_label = _build(ctx, slug)
    leaves = root.leaves()
    cut = ctx.opt.get("cut")
    n_clusters = 0
    if cut is not None:
        try:
            cut = float(cut)
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: options.cut must be a number (a distance on the axis)") from exc
        counter = [0]
        _assign_clusters(root, cut, counter)
        n_clusters = counter[0]
    lw = ctx.label_width([lf.name for lf in leaves]) + 14
    gutter = float(ctx.opt.get("callout_width", 210)) if ctx.spec.get("annotations") else 0
    plot = ctx.plot_rect(left=24, right=24 + lw + gutter, top=24, bottom=40)
    # root on the left, leaves on the right at distance 0
    x = Linear([0, root.height], [plot.x1, plot.x], zero=True)
    step = plot.h / len(leaves)
    for i, lf in enumerate(leaves):
        lf.y = plot.y + step * (i + 0.5)

    def set_y(n):
        if n.leaf:
            return n.y
        ys = [set_y(c) for c in n.children]
        n.y = (min(ys) + max(ys)) / 2
        return n.y

    set_y(root)
    axes.x_linear(ctx, x, plot, title=ctx.opt.get("value_title", axis_label), fmt_key="format")
    colored = 0 < n_clusters <= 6
    links = []

    def color_of(n):
        if colored and n.cluster >= 0:
            return ctx.series(n.cluster)
        return ctx.c("muted")

    def draw(n):
        if n.leaf:
            return
        for c in n.children:
            col = color_of(c) if (colored and c.cluster >= 0) else ctx.c("muted")
            pts = [(x(n.height), n.y), (x(n.height), c.y), (x(c.height), c.y)]
            links.append(svg.el("path", d=svg.path_d(pts), fill="none", stroke=col,
                                stroke_width=1.75 if col != ctx.c("muted") else 1.25, stroke_linejoin="round"))
            draw(c)
        links.append(svg.el("circle", svg.title(f"merge at {ctx.fmt(n.height)}"), cx=float(x(n.height)), cy=float(n.y),
                            r=2, fill=ctx.c("muted"), data_v=f"{n.height:g}"))

    draw(root)
    ctx.add(svg.g(links, class_="tree"))
    if cut is not None:
        cx = x(cut)
        ctx.add(svg.el("line", x1=float(cx), x2=float(cx), y1=float(plot.y - 6), y2=float(plot.y1), stroke=ctx.c("link"),
                       stroke_width=1.25, stroke_dasharray="4,3"))
        ctx.add(ctx.mono(cx, plot.y - 10, f"cut {ctx.fmt(cut)} → {n_clusters} clusters", size=10, role="link",
                         anchor="middle"))
    labels = []
    for lf in leaves:
        focus = ctx.is_focus(lf.name)
        dot = ctx.c("accent") if focus else color_of(lf)
        labels.append(svg.el("circle", cx=float(plot.x1), cy=float(lf.y), r=4 if focus else 3, fill=dot))
        labels.append(ctx.label(plot.x1 + 10, lf.y + FONT_LABEL * 0.36, lf.name, size=FONT_LABEL,
                                role="accent" if focus else "ink", weight=600 if focus else 500))
        ctx.anchor(lf.name, plot.x1 + 14 + textlib.width(lf.name, FONT_LABEL, "sans", 500), lf.y)
    ctx.add_overlay(*labels)
    ctx.svg_attrs["baseline-zero"] = "true"
    gutter_callouts(ctx, plot.x1 + lw + 12)
