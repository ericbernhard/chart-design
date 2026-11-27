"""Hierarchy helpers for treemap, sunburst, icicle (and dendrogram's nested input).

Accepted `data` shapes:
  1. Nested object: {"name": "All", "children": [{"name": "A", "children": [{"name": "a1", "value": 3}]}]}
     Leaves carry `value` (or the column named by `encoding.value`). Internal values are the sum of leaves.
  2. Rows + `encoding.levels` (list of columns, outermost first) + `encoding.value`:
     [{"area": "Compute", "service": "VMs", "cost": 41}] with {"levels": ["area", "service"], "value": "cost"}.
"""
from __future__ import annotations

import math

from ..ctx import SpecError


class Node:
    __slots__ = ("name", "value", "children", "parent", "depth", "key", "group", "rect", "geom")

    def __init__(self, name: str, value: float = 0.0, parent=None):
        self.name = name
        self.value = value
        self.children: list[Node] = []
        self.parent = parent
        self.depth = 0 if parent is None else parent.depth + 1
        self.key = name if parent is None or parent.parent is None else f"{parent.key} / {name}"
        self.group = 0

    @property
    def leaf(self) -> bool:
        return not self.children

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def leaves(self):
        return [n for n in self.walk() if n.leaf]

    @property
    def height(self) -> int:
        return 0 if self.leaf else 1 + max(c.height for c in self.children)

    def ancestors(self):
        n = self
        while n is not None:
            yield n
            n = n.parent


def _num(v, where: str, slug: str) -> float:
    try:
        f = float(v)
    except (TypeError, ValueError) as exc:
        raise SpecError(f"{slug}: {where} value {v!r} is not a number") from exc
    if not math.isfinite(f) or f < 0:
        raise SpecError(f"{slug}: {where} value {v!r} must be a finite number ≥ 0 (areas and angles can't be negative)")
    return f


def _from_nested(obj: dict, slug: str, vkey: str, parent=None) -> Node:
    if not isinstance(obj, dict) or "name" not in obj:
        raise SpecError(f"{slug}: every node in the nested `data` needs a `name` (and `children` or `{vkey}`)")
    node = Node(str(obj["name"]), parent=parent)
    kids = obj.get("children")
    if kids:
        if not isinstance(kids, list):
            raise SpecError(f"{slug}: `children` of {node.name!r} must be a list")
        node.children = [_from_nested(k, slug, vkey, node) for k in kids]
    elif vkey in obj:
        node.value = _num(obj[vkey], f"leaf {node.name!r}", slug)
    else:
        raise SpecError(f"{slug}: leaf {node.name!r} has no `{vkey}`")
    return node


def _from_rows(ctx, slug: str) -> Node:
    levels = ctx.enc.get("levels")
    vcol = ctx.enc.get("value")
    if not isinstance(levels, list) or not levels or not vcol:
        raise SpecError(f"{slug}: give nested `data` ({{name, children}}), or rows with "
                        f"`encoding.levels` (list of columns, outermost first) and `encoding.value`")
    cols = set(ctx.data[0].keys()) if ctx.data else set()
    for c in [*levels, vcol]:
        if c not in cols:
            raise SpecError(f"{slug}: encoding column {c!r} is not in the data (have: {', '.join(sorted(cols))})")
    root = Node(str(ctx.opt.get("root_label", "All")))
    for i, row in enumerate(ctx.data):
        cur = root
        for col in levels:
            name = row.get(col)
            if name is None or str(name) == "":
                raise SpecError(f"{slug}: row {i} has an empty {col!r}")
            nxt = next((c for c in cur.children if c.name == str(name)), None)
            if nxt is None:
                nxt = Node(str(name), parent=cur)
                cur.children.append(nxt)
            cur = nxt
        if cur.children:
            raise SpecError(f"{slug}: row {i} ends at {cur.name!r}, which also has children")
        cur.value += _num(row.get(vcol), f"row {i} {vcol!r}", slug)
    return root


def parse_tree(ctx, slug: str) -> Node:
    vkey = ctx.enc.get("value", "value") if isinstance(ctx.data, dict) else None
    root = _from_nested(ctx.data, slug, vkey) if isinstance(ctx.data, dict) else _from_rows(ctx, slug)
    if root.leaf:
        raise SpecError(f"{slug}: the hierarchy has no children")
    _sum(root)
    if root.value <= 0:
        raise SpecError(f"{slug}: every value is zero; nothing to draw")
    for i, top in enumerate(root.children):
        for n in top.walk():
            n.group = i
    return root


def _sum(n: Node) -> float:
    if n.children:
        n.value = sum(_sum(c) for c in n.children)
    return n.value


def sort_tree(n: Node, order: str = "desc") -> None:
    if order == "desc":
        n.children.sort(key=lambda c: -c.value)
    elif order == "asc":
        n.children.sort(key=lambda c: c.value)
    for c in n.children:
        sort_tree(c, order)


# ---------------------------------------------------------------- squarified treemap (Bruls et al. 2000)


def squarify(values: list[float], x0: float, y0: float, w: float, h: float, ratio: float = 1.618034):
    """Port of d3.treemapSquarify (Bruls et al.): returns [(x, y, w, h)] in input order.
    Pass values sorted descending for the best aspect ratios. Every row is sized by its share of
    the remaining total and every cell by its share of the row, so area ∝ value exactly."""
    n = len(values)
    out = [(x0, y0, 0.0, 0.0)] * n
    x1, y1 = x0 + w, y0 + h
    value = float(sum(values))
    i0 = i1 = 0
    while i0 < n:
        dx, dy = x1 - x0, y1 - y0
        sum_v = 0.0
        while True:  # next non-empty node
            sum_v = values[i1]
            i1 += 1
            if sum_v or i1 >= n:
                break
        min_v = max_v = sum_v
        alpha = max(dy / dx, dx / dy) / (value * ratio) if dx > 0 and dy > 0 and value > 0 else 0
        beta = sum_v * sum_v * alpha
        min_ratio = max(max_v / beta, beta / min_v) if beta > 0 and min_v > 0 else float("inf")
        while i1 < n:
            v = values[i1]
            sum_v += v
            min_v, max_v = min(min_v, v), max(max_v, v)
            beta = sum_v * sum_v * alpha
            new_ratio = max(max_v / beta, beta / min_v) if beta > 0 and min_v > 0 else float("inf")
            if new_ratio > min_ratio:
                sum_v -= v
                break
            min_ratio = new_ratio
            i1 += 1
        row = range(i0, i1)
        if dx < dy:  # dice: a band across the top, cells split along x
            band = dy * sum_v / value if value else dy
            cx = x0
            for i in row:
                cw = dx * values[i] / sum_v if sum_v else 0.0
                out[i] = (cx, y0, cw, band)
                cx += cw
            y0 += band
        else:  # slice: a strip down the left, cells split along y
            strip = dx * sum_v / value if value else dx
            cy = y0
            for i in row:
                ch = dy * values[i] / sum_v if sum_v else 0.0
                out[i] = (x0, cy, strip, ch)
                cy += ch
            x0 += strip
        value -= sum_v
        i0 = i1
    return out


def gutter_callouts(ctx, gutter_x: float) -> None:
    """Callouts that give no `dx` start in the right gutter (x = gutter_x), so their text never sits on
    filled marks. Works on a copy: ctx.spec is rebound for this render only, the caller's spec is untouched."""
    notes = ctx.spec.get("annotations") or []
    if not notes:
        return
    out = []
    for note in notes:
        target = str(note.get("target", ""))
        if "dx" not in note and target in ctx.anchors:
            ax, _ = ctx.anchors[target]
            note = dict(note, dx=gutter_x - ax)
        out.append(note)
    ctx.spec = dict(ctx.spec, annotations=out)


def fit_lines(name: str, max_w: float, max_lines: int, size: float, family: str = "sans") -> list[str]:
    """Wrap to at most max_lines, truncating any line (or single long word) that still overflows."""
    from .. import text as textlib

    lines = textlib.wrap(name, max_w, size, family, max_lines=max_lines)
    return [textlib.truncate(ln, max_w, size, family) for ln in lines]


def is_focal(ctx, node) -> bool:
    return ctx.is_focus(node.name) or ctx.is_focus(node.key)


def depth_fill(ctx, node, root) -> str:
    """Top-level branches take the series palette (≤6) or `muted`; deeper levels lighten the same hue.
    A focal node (or anything under it) is `accent`."""
    if any(is_focal(ctx, a) for a in node.ancestors()):
        return ctx.alpha("accent", 1.0 if is_focal(ctx, node) else 0.7)
    fade = max(0.4, 1.0 - 0.22 * (node.depth - 1))
    if ctx.focus:
        fade *= 0.7
    if len(root.children) <= 6:
        return ctx.alpha(f"series-{node.group + 1}", fade)
    return ctx.alpha("muted", fade * 0.9)
