"""Bubble map: circles at real US locations, AREA ∝ value (rule 10), over a quiet state basemap."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Sqrt
from . import _geo
from ._rel_graph import LabelPlacer
from ._rel_keys import size_key, size_key_values

META = {
    "slug": "bubble-map",
    "name": "Bubble map",
    "family": "map",
    "encoding": "area at a geographic position",
    "best_for": "Counts or totals at places (cities, sites, stores) where both location and magnitude matter",
    "read": "Each circle sits on its place; its area is the value, so a circle with twice the area has twice the amount. The nested circles in the key give the scale.",
    "why": "Raw counts belong on circles, not on shaded regions: a circle's size carries the amount without letting a large, empty state look important.",
    "watch": "Readers underestimate area differences, and big circles hide small neighbors (they are drawn largest first). Keep exact values in labels or tooltips and keep the series under ~40 places.",
}


def render(ctx) -> None:
    slug = META["slug"]
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError(f"{slug}: `data` must be rows like {{\"city\": \"Denver\", \"lon\": -104.99, \"lat\": 39.74, \"n\": 120}}")
    l_col = ctx.field("label")
    v_col = ctx.field("size")
    lon_col = ctx.enc.get("lon", "lon")
    lat_col = ctx.enc.get("lat", "lat")
    pts = []
    for i, row in enumerate(ctx.data):
        lon = _geo.lonlat_field(row, (lon_col,), slug, i)
        lat = _geo.lonlat_field(row, (lat_col,), slug, i)
        try:
            v = float(row.get(v_col))
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: row {i} {v_col!r} = {row.get(v_col)!r} is not a number") from exc
        if v < 0:
            raise SpecError(f"{slug}: row {i} {v_col!r} is negative; circle area can't show a negative amount")
        if _geo.project(lon, lat) is None:
            raise SpecError(f"{slug}: row {i} ({lon}, {lat}) is outside the US map (lower 48, Alaska, Hawaii)")
        pts.append({"label": str(row.get(l_col)), "lon": lon, "lat": lat, "v": v})
    vmax = max(p["v"] for p in pts)
    if vmax <= 0:
        raise SpecError(f"{slug}: every {v_col!r} is zero")

    plot = ctx.plot_rect(left=24, right=24, top=8, bottom=10)
    fit = _geo.Fit(plot, align=ctx.opt.get("align", "left"))
    ctx.add(_geo.state_paths(ctx, fit, lambda f, s: ctx.c("paper-2"), stroke_role="rule-solid", stroke_width=0.5))
    rmax = float(ctx.opt.get("max_radius", min(plot.w, plot.h) * 0.075))
    rs = Sqrt(vmax, rmax)
    for p in pts:
        p["x"], p["y"] = fit.lonlat(p["lon"], p["lat"])
        p["r"] = rs(p["v"])

    circles = []
    for p in sorted(pts, key=lambda q: -q["v"]):  # largest first so small circles stay on top
        focus = ctx.is_focus(p["label"])
        col = ctx.c("accent") if focus else ctx.c("muted")
        circles.append(svg.el("circle", svg.title(f"{p['label']}: {ctx.fmt(p['v'])}"), cx=float(p["x"]), cy=float(p["y"]),
                              r=float(p["r"]), fill=ctx.alpha("accent" if focus else "muted", 0.55 if focus else 0.38),
                              stroke=col, stroke_width=1.25 if focus else 0.9, **ctx.area_attrs(p["v"], "size")))
        ctx.anchor(p["label"], p["x"], p["y"])
    ctx.add(svg.g(circles, class_="bubbles"))

    # size key in the bottom-right corner (Atlantic), on the chart's own scale
    kvals = size_key_values(vmax)
    key_title = ctx.opt.get("key_title") or ctx.spec.get("units") or v_col
    kfmt = lambda v: ctx.fmt(v)  # noqa: E731
    kw = 2 * rs(kvals[0]) + 10 + max(textlib.width(kfmt(v), 10, "mono") for v in kvals)
    kw = max(kw, textlib.width(key_title.upper(), 10, "mono") * 1.15)
    kx = ctx.W - 24 - kw
    key_w, key_h = size_key(ctx, kx, plot.y1, rs, kvals, kfmt, key_title)

    # direct labels: focus first, then the largest; keep only those that don't collide
    placer = LabelPlacer((4, 4, ctx.W - 4, plot.y1), obstacles=[(kx - 6, plot.y1 - key_h - 6, ctx.W, plot.y1)])
    n_labels = int(ctx.opt.get("labels", 8))
    order = sorted(pts, key=lambda q: (not ctx.is_focus(q["label"]), -q["v"]))
    shown = 0
    for p in order:
        if shown >= n_labels and not ctx.is_focus(p["label"]):
            break
        name, val = p["label"], ctx.fmt(p["v"])
        tw = max(textlib.width(name, FONT_LABEL, "sans", 600), textlib.width(val, FONT_VALUE, "mono"))
        h = FONT_LABEL + FONT_VALUE + 4
        x, y, r = p["x"], p["y"], p["r"]
        cands = [
            (x + r + 5, y - h / 2, x + r + 5 + tw, y + h / 2, "start"),
            (x - r - 5 - tw, y - h / 2, x - r - 5, y + h / 2, "end"),
            (x - tw / 2, y - r - 4 - h, x + tw / 2, y - r - 4, "middle"),
            (x - tw / 2, y + r + 4, x + tw / 2, y + r + 4 + h, "middle"),
        ]
        i = placer.try_place([c[:4] for c in cands])
        if i is None:
            continue
        x0, y0, x1, _, anchor = cands[i]
        tx = x0 if anchor == "start" else x1 if anchor == "end" else (x0 + x1) / 2
        role = "accent" if ctx.is_focus(name) else "ink"
        halo = dict(stroke=ctx.c("paper"), stroke_width=3, paint_order="stroke", stroke_linejoin="round")
        ctx.add_overlay(ctx.label(tx, y0 + FONT_LABEL - 1, name, size=FONT_LABEL, role=role, anchor=anchor, **halo))
        ctx.add_overlay(ctx.mono(tx, y0 + FONT_LABEL + FONT_VALUE + 2, val, size=FONT_VALUE,
                                 role="accent" if ctx.is_focus(name) else "muted", anchor=anchor, weight=500, **halo))
        shown += 1
