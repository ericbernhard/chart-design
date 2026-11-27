"""Graph helpers for network, arc diagram, chord, adjacency matrix and sankey.

Accepted `data` shapes:
  1. {"nodes": [{"id": "a", "label": "Ana", "group": "Sales"}], "links": [{"source": "a", "target": "b", "value": 3}]}
     `label`, `group` and `value` are optional on nodes; `value` defaults to 1 on links.
  2. Rows of links: [{"from": "a", "to": "b", "n": 3}] with encoding {"source": "from", "target": "to", "value": "n"};
     nodes are inferred in first-seen order.
"""
from __future__ import annotations

import math

from ..ctx import SpecError


class Graph:
    def __init__(self, nodes: list[dict], links: list[dict]):
        self.nodes = nodes            # [{"id", "label", "group", "value"}]
        self.links = links            # [{"source", "target", "value"}]
        self.index = {n["id"]: i for i, n in enumerate(nodes)}

    def node(self, nid) -> dict:
        return self.nodes[self.index[nid]]

    def groups(self) -> list:
        seen, out = set(), []
        for n in self.nodes:
            g = n.get("group")
            if g is not None and g not in seen:
                seen.add(g)
                out.append(g)
        return out

    def strength(self) -> dict:
        s = {n["id"]: 0.0 for n in self.nodes}
        for lk in self.links:
            s[lk["source"]] += lk["value"]
            s[lk["target"]] += lk["value"]
        return s

    def degree(self) -> dict:
        d = {n["id"]: 0 for n in self.nodes}
        for lk in self.links:
            d[lk["source"]] += 1
            d[lk["target"]] += 1
        return d


def _val(v, where: str, slug: str) -> float:
    try:
        f = float(v)
    except (TypeError, ValueError) as exc:
        raise SpecError(f"{slug}: {where} value {v!r} is not a number") from exc
    if not math.isfinite(f) or f < 0:
        raise SpecError(f"{slug}: {where} value {v!r} must be ≥ 0")
    return f


def parse_graph(ctx, slug: str, directed: bool = False) -> Graph:
    data = ctx.data
    if isinstance(data, dict):
        raw_nodes, raw_links = data.get("nodes"), data.get("links")
        if not isinstance(raw_links, list) or not raw_links:
            raise SpecError(f"{slug}: `data.links` must be a non-empty list of {{source, target, value}}")
        nodes, seen = [], set()
        if raw_nodes is not None:
            if not isinstance(raw_nodes, list):
                raise SpecError(f"{slug}: `data.nodes` must be a list of {{id, label?, group?}}")
            for i, n in enumerate(raw_nodes):
                if not isinstance(n, dict) or n.get("id") in (None, ""):
                    raise SpecError(f"{slug}: data.nodes[{i}] needs an `id`")
                nid = str(n["id"])
                if nid in seen:
                    raise SpecError(f"{slug}: duplicate node id {nid!r}")
                seen.add(nid)
                nodes.append({"id": nid, "label": str(n.get("label", nid)), "group": n.get("group"),
                              "value": n.get("value")})
        links = []
        for i, lk in enumerate(raw_links):
            if not isinstance(lk, dict) or "source" not in lk or "target" not in lk:
                raise SpecError(f"{slug}: data.links[{i}] needs `source` and `target`")
            links.append({"source": str(lk["source"]), "target": str(lk["target"]),
                          "value": _val(lk.get("value", 1), f"data.links[{i}]", slug)})
    elif isinstance(data, list) and data:
        s_col = ctx.field("source")
        t_col = ctx.field("target")
        v_col = ctx.field("value", required=False)
        nodes, seen, links = [], set(), []
        for i, row in enumerate(data):
            links.append({"source": str(row.get(s_col)), "target": str(row.get(t_col)),
                          "value": _val(row.get(v_col, 1) if v_col else 1, f"row {i}", slug)})
        raw_nodes = None
    else:
        raise SpecError(f"{slug}: `data` must be {{\"nodes\": [...], \"links\": [...]}} or a list of link rows")

    if raw_nodes is None:
        for lk in links:
            for nid in (lk["source"], lk["target"]):
                if nid not in seen:
                    seen.add(nid)
                    nodes.append({"id": nid, "label": nid, "group": None, "value": None})
    ids = {n["id"] for n in nodes}
    merged: dict[tuple[str, str], dict] = {}
    for i, lk in enumerate(links):
        for end in ("source", "target"):
            if lk[end] not in ids:
                raise SpecError(f"{slug}: link {i} {end} {lk[end]!r} is not a node id (add it to data.nodes)")
        if lk["source"] == lk["target"] and slug != "adjacency-matrix":
            raise SpecError(f"{slug}: link {i} connects {lk['source']!r} to itself; self-loops aren't drawn here")
        key = (lk["source"], lk["target"]) if directed else tuple(sorted((lk["source"], lk["target"])))
        if key in merged:
            merged[key]["value"] += lk["value"]
        else:
            merged[key] = dict(lk)
    return Graph(nodes, list(merged.values()))


def link_key(a: str, b: str) -> str:
    return f"{a} → {b}"


def boxes_overlap(a, b, pad: float = 2.0) -> bool:
    """a, b = (x0, y0, x1, y1)."""
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


class LabelPlacer:
    """Greedy, order-dependent placement: a label is kept only if its box hits nothing kept so far."""

    def __init__(self, bounds, obstacles=None):
        self.bounds = bounds  # (x0, y0, x1, y1)
        self.boxes = list(obstacles or [])

    def fits(self, box) -> bool:
        x0, y0, x1, y1 = self.bounds
        if box[0] < x0 or box[1] < y0 or box[2] > x1 or box[3] > y1:
            return False
        return not any(boxes_overlap(box, b) for b in self.boxes)

    def try_place(self, candidates) -> int | None:
        """candidates: list of boxes in preference order; returns the index placed, or None."""
        for i, box in enumerate(candidates):
            if self.fits(box):
                self.boxes.append(box)
                return i
        return None

    def block(self, box) -> None:
        self.boxes.append(box)
