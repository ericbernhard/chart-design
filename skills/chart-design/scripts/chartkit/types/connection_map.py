"""Connection map: great-circle routes between US places; line width ∝ flow."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from . import _geo
from ._rel_graph import LabelPlacer, link_key

META = {
    "slug": "connection-map",
    "name": "Connection map",
    "family": "map",
    "encoding": "great-circle lines between positions; line width",
    "best_for": "Routes, shipments or migrations between places, where the geography of the links is the message",
    "read": "Each curve joins two places along the shortest path on the globe; a thicker line carries more. Dots mark the places.",
    "why": "When the question is which places connect and how the network spreads across the country, drawing the routes on the map answers it directly.",
    "watch": "Line width is a coarse encoding and long routes draw the eye whatever their volume. With more than ~40 links the map becomes a hairball; aggregate or focus on one hub.",
}


def _parse(ctx, slug):
    data = ctx.data
    if not isinstance(data, dict) or not isinstance(data.get("nodes"), list) or not isinstance(data.get("links"), list):
        raise SpecError(f"{slug}: `data` must be {{\"nodes\": [{{id, lon, lat}}], \"links\": [{{source, target, value}}]}}")
    nodes = {}
    for i, n in enumerate(data["nodes"]):
        if not isinstance(n, dict) or n.get("id") in (None, ""):
            raise SpecError(f"{slug}: data.nodes[{i}] needs an `id`")
        lon = _geo.lonlat_field(n, ("lon",), slug, i)
        lat = _geo.lonlat_field(n, ("lat",), slug, i)
        if _geo.project(lon, lat) is None:
            raise SpecError(f"{slug}: data.nodes[{i}] ({lon}, {lat}) is outside the US map")
        nodes[str(n["id"])] = {"id": str(n["id"]), "label": str(n.get("label", n["id"])), "lon": lon, "lat": lat}
    links = []
    for i, lk in enumerate(data["links"]):
        s, t = str(lk.get("source")), str(lk.get("target"))
        for end, nid in (("source", s), ("target", t)):
            if nid not in nodes:
                raise SpecError(f"{slug}: data.links[{i}] {end} {nid!r} is not a node id")
        try:
            v = float(lk.get("value", 1))
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: data.links[{i}] value {lk.get('value')!r} is not a number") from exc
        if v < 0:
            raise SpecError(f"{slug}: data.links[{i}] value must be ≥ 0")
        links.append({"source": s, "target": t, "value": v})
    if not links:
        raise SpecError(f"{slug}: `data.links` is empty")
    return nodes, links


def render(ctx) -> None:
    slug = META["slug"]
    nodes, links = _parse(ctx, slug)
    plot = ctx.plot_rect(left=24, right=24, top=8, bottom=10)
    fit = _geo.Fit(plot, align=ctx.opt.get("align", "center"))
    ctx.add(_geo.state_paths(ctx, fit, lambda f, s: ctx.c("paper-2"), stroke_role="rule-solid", stroke_width=0.5))
    for n in nodes.values():
        n["x"], n["y"] = fit.lonlat(n["lon"], n["lat"])

    vmax = max(lk["value"] for lk in links) or 1.0
    wmax = float(ctx.opt.get("max_width", 7))
    focus_nodes = {f for f in ctx.focus if f in nodes}

    def is_focal(lk):
        return (ctx.is_focus(link_key(lk["source"], lk["target"])) or lk["source"] in focus_nodes
                or lk["target"] in focus_nodes)

    paths = []
    for lk in sorted(links, key=lambda q: (is_focal(q), q["value"])):  # focal and heavy links on top
        a, b = nodes[lk["source"]], nodes[lk["target"]]
        pts = [fit.lonlat(lon, lat) for lon, lat in _geo.great_circle(a["lon"], a["lat"], b["lon"], b["lat"], 40)]
        pts = [p for p in pts if p is not None]
        # bow the route slightly so overlapping corridors separate (great circles on a conic look nearly straight)
        bow = float(ctx.opt.get("bow", 0.12))
        if bow and len(pts) > 2:
            (x0, y0), (x1, y1) = pts[0], pts[-1]
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length, dx / length
            if ny > 0:
                nx, ny = -nx, -ny  # always bow upward (north)
            k = len(pts) - 1
            pts = [(x + nx * bow * length * math.sin(math.pi * i / k), y + ny * bow * length * math.sin(math.pi * i / k))
                   for i, (x, y) in enumerate(pts)]
        w = max(0.6, wmax * lk["value"] / vmax)
        focal = is_focal(lk)
        key = link_key(lk["source"], lk["target"])
        paths.append(svg.el("path", svg.title(f"{a['label']} → {b['label']}: {ctx.fmt(lk['value'])}"),
                            d=svg.path_d(pts), fill="none",
                            stroke=ctx.alpha("accent", 0.8) if focal else ctx.alpha("muted", 0.45),
                            stroke_width=round(w, 2), stroke_linecap="round", data_v=f"{lk['value']:g}"))
        mid = pts[len(pts) // 2]
        ctx.anchor(key, *mid)
    ctx.add(svg.g(paths, class_="routes"))

    # node dots; volume through each node decides label priority
    through = {nid: 0.0 for nid in nodes}
    for lk in links:
        through[lk["source"]] += lk["value"]
        through[lk["target"]] += lk["value"]
    dots = []
    for n in nodes.values():
        f = n["id"] in focus_nodes
        dots.append(svg.el("circle", svg.title(f"{n['label']}: {ctx.fmt(through[n['id']])} total"),
                           cx=float(n["x"]), cy=float(n["y"]), r=5.5 if f else 3.5,
                           fill=ctx.c("accent") if f else ctx.c("ink"), stroke=ctx.c("paper"), stroke_width=1.25))
        ctx.anchor(n["id"], n["x"], n["y"])
        if n["label"] != n["id"]:
            ctx.anchor(n["label"], n["x"], n["y"])
    ctx.add(svg.g(dots, class_="places"))

    placer = LabelPlacer((4, 4, ctx.W - 4, plot.y1),
                         obstacles=[(n["x"] - 4, n["y"] - 4, n["x"] + 4, n["y"] + 4) for n in nodes.values()])
    halo = dict(stroke=ctx.c("paper"), stroke_width=3, paint_order="stroke", stroke_linejoin="round")
    for n in sorted(nodes.values(), key=lambda q: (q["id"] not in focus_nodes, -through[q["id"]])):
        f = n["id"] in focus_nodes
        size = FONT_LABEL if f else FONT_LABEL - 1
        tw = textlib.width(n["label"], size, "sans", 600)
        x, y = n["x"], n["y"]
        cands = [(x + 8, y - size / 2 - 2, x + 8 + tw, y + size / 2), (x - 8 - tw, y - size / 2 - 2, x - 8, y + size / 2),
                 (x - tw / 2, y - 8 - size, x + tw / 2, y - 6), (x - tw / 2, y + 7, x + tw / 2, y + 9 + size)]
        i = placer.try_place(cands)
        if i is None:
            continue
        x0, y0, x1, y1 = cands[i]
        anchor = ("start", "end", "middle", "middle")[i]
        tx = x0 if anchor == "start" else x1 if anchor == "end" else (x0 + x1) / 2
        ctx.add_overlay(ctx.label(tx, y1 - 2, n["label"], size=size, role="accent" if f else "ink", anchor=anchor, **halo))
    # one width key: the heaviest route's value, drawn at its true width
    kx, ky = ctx.W - 24, plot.y1 - 4
    top = max(links, key=lambda q: q["value"])
    lab = f"{ctx.fmt(top['value'])} {ctx.opt.get('key_unit', ctx.spec.get('units', ''))}".strip()
    lw = textlib.width(lab, FONT_VALUE, "mono")
    ctx.add(svg.el("line", x1=float(kx - lw - 46), x2=float(kx - lw - 10), y1=float(ky - 4), y2=float(ky - 4),
                   stroke=ctx.alpha("muted", 0.45), stroke_width=wmax, stroke_linecap="round"))
    ctx.add(ctx.mono(kx, ky, lab, size=FONT_VALUE, anchor="end"))
