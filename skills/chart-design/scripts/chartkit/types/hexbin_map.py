"""Hexbin (hex tile) map: one equal-size hexagon per US state, shaded by value on a classed ramp."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, SpecError
from . import _geo
from ._rel_keys import Classes, key_width, ramp_key

META = {
    "slug": "hexbin-map",
    "name": "Hexbin map",
    "family": "map",
    "encoding": "color (sequential lightness) on equal-area tiles",
    "best_for": "A state-level rate where small states matter as much as big ones (DC, RI, DE stay visible)",
    "read": "Each hexagon is one state at roughly its place on the map; darker means a higher value. Every state gets the same area, so none dominates by size.",
    "why": "A choropleth lets Montana outweigh New Jersey by land area alone. Equal tiles give every state the same visual weight and room for a label and value.",
    "watch": "Shapes and neighbors are approximate; readers lose true geography and some adjacencies. Color is still the least precise encoding, so print values when exact comparison matters.",
}


def _hex(cx: float, cy: float, r: float) -> str:
    pts = [(cx + r * math.cos(math.radians(60 * i - 30)), cy + r * math.sin(math.radians(60 * i - 30)))
           for i in range(6)]
    return svg.path_d(pts, close=True)


def render(ctx) -> None:
    slug = META["slug"]
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError(f"{slug}: `data` must be a non-empty list of rows like {{\"state\": \"CA\", \"value\": 12}}")
    s_col = ctx.field("region")
    v_col = ctx.field("value")
    states = _geo.states()
    vals: dict[str, float] = {}
    for i, row in enumerate(ctx.data):
        fips = _geo.lookup(row.get(s_col), f"{slug}: row {i} {s_col!r}")
        v = row.get(v_col)
        if v is None:
            continue
        try:
            vals[states[fips]["abbr"]] = float(v)
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: row {i} {v_col!r} = {v!r} is not a number") from exc
    if not vals:
        raise SpecError(f"{slug}: no state has a value")
    classes = Classes(ctx, list(vals.values()), n=int(ctx.opt.get("classes", 5)), breaks=ctx.opt.get("breaks"),
                      midpoint=ctx.opt.get("midpoint"), slug=slug)
    tick = ctx.tick_fmt(classes.step)
    no_data = [a for a in _geo.HEX_GRID if a not in vals]

    key_h = 44
    plot = ctx.plot_rect(left=24, right=24, top=8, bottom=key_h)
    cols = max(c for c, _ in _geo.HEX_GRID.values()) + 1.5   # odd rows shift half a tile
    rows = max(r for _, r in _geo.HEX_GRID.values())
    gap = 2.0
    # pointy-top: width = sqrt(3)·R per column, rows 1.5·R apart, total height (1.5·rows + 2)·R
    R = min(plot.w / (cols * math.sqrt(3)), plot.h / (1.5 * rows + 2))
    tile_w = math.sqrt(3) * R
    grid_w, grid_h = cols * tile_w, (1.5 * rows + 2) * R
    align = ctx.opt.get("align", "center")
    ox = plot.x + (0 if align == "left" else (plot.w - grid_w) / 2) + tile_w / 2
    oy = plot.y + (plot.h - grid_h) / 2 + R

    pat_id = ctx.uid("nodata")
    hatch = svg.el("pattern", svg.el("path", d="M0,6 L6,0", stroke=ctx.c("rule-solid"), stroke_width=1),
                   id=pat_id, width=6, height=6, patternUnits="userSpaceOnUse")
    ctx.add(svg.el("defs", hatch))
    tiles, labels = [], []
    by_abbr = {s["abbr"]: s for s in states.values()}
    for abbr, (c, r) in _geo.HEX_GRID.items():
        cx = ox + (c + (0.5 if r % 2 else 0)) * tile_w
        cy = oy + r * 1.5 * R
        has = abbr in vals
        fill = classes(vals[abbr]) if has else f"url(#{pat_id})"
        focus = ctx.is_focus(abbr) or ctx.is_focus(by_abbr[abbr]["name"])
        name = by_abbr[abbr]["name"]
        tip = f"{name}: {ctx.fmt(vals[abbr])}" if has else f"{name}: no data"
        tiles.append(svg.el("path", svg.title(tip), d=_hex(cx, cy, R - gap / 2), fill=fill,
                            stroke=ctx.c("accent") if focus else (ctx.c("rule-solid") if not has else "none"),
                            stroke_width=2.5 if focus else 0.75, data_v=f"{vals[abbr]:g}" if has else None,
                            data_nodata="true" if not has else None))
        role = ctx.text_on(fill) if has else ctx.c("ink")
        show_val = R >= 22 and ctx.opt.get("values", True)
        ay = cy + (-1 if show_val else 4)
        labels.append(ctx.label(cx, ay, abbr, size=FONT_LABEL if R >= 18 else 10, role=role, anchor="middle"))
        if show_val:
            v = ctx.fmt(vals[abbr]) if has else "no data"
            size = 10 if textlib.width(v, 10, "mono") <= tile_w - 8 else 9
            labels.append(ctx.mono(cx, cy + 12, textlib.truncate(v, tile_w - 6, size, "mono"), size=size,
                                   role=role, anchor="middle", weight=500))
        for key in (abbr, name, _geo.lookup(abbr)):
            ctx.anchor(key, cx, cy)
    ctx.add(svg.g(tiles, class_="tiles"))
    ctx.add_overlay(*labels)

    title = ctx.opt.get("key_title") or ctx.spec.get("units") or v_col
    kw = key_width(classes, tick, no_data=bool(no_data))
    kx = max(24.0, min(ox - tile_w / 2 + grid_w - kw, ctx.W - 24 - kw))
    ramp_key(ctx, kx, plot.y1 + 14, classes, title, tick, no_data_fill=f"url(#{pat_id})" if no_data else None)
