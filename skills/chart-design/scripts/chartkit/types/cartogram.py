"""Cartogram (Dorling): one circle per US state, AREA ∝ value, nudged apart from its true centroid."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Sqrt
from . import _geo
from ._rel_keys import Classes, key_width, ramp_key, size_key, size_key_values

META = {
    "slug": "cartogram",
    "name": "Cartogram",
    "family": "map",
    "encoding": "area (circle per state, Dorling)",
    "best_for": "State totals (people, customers, votes, dollars) where land area would otherwise mislead",
    "read": "Each circle is a state, near where it sits on the map; its area is the value. Big circles are big amounts, not big territories.",
    "why": "A shaded map gives Wyoming more ink than New Jersey. Resizing each state by its value puts the visual weight where the quantity is while keeping a rough map layout.",
    "watch": "Positions are pushed apart to stop overlaps, so neighbors drift; area is read less precisely than length. Add a sorted bar chart when exact rank matters.",
    "size": "doc-inline",
}


def _relax(items, iterations: int, pad: float, pull: float = 0.06) -> None:
    """Deterministic collision relaxation: separate overlapping circles, pull each back to its centroid."""
    for _ in range(iterations):
        for i in range(len(items)):
            a = items[i]
            for j in range(i + 1, len(items)):
                b = items[j]
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                d = math.hypot(dx, dy)
                need = a["r"] + b["r"] + pad
                if d < need:
                    if d < 1e-6:
                        dx, dy, d = 1e-3 * (j - i), 1e-3, 1e-3
                    push = (need - d) / d * 0.5
                    wa = b["r"] ** 2 / (a["r"] ** 2 + b["r"] ** 2)
                    wb = 1 - wa
                    a["x"] -= dx * push * wa
                    a["y"] -= dy * push * wa
                    b["x"] += dx * push * wb
                    b["y"] += dy * push * wb
        for it in items:
            it["x"] += (it["x0"] - it["x"]) * pull
            it["y"] += (it["y0"] - it["y"]) * pull


def render(ctx) -> None:
    slug = META["slug"]
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError(f"{slug}: `data` must be rows like {{\"state\": \"CA\", \"accounts\": 412}}")
    s_col = ctx.field("region")
    v_col = ctx.field("size")
    c_col = ctx.field("color", required=False)
    states = _geo.states()
    items = []
    for i, row in enumerate(ctx.data):
        fips = _geo.lookup(row.get(s_col), f"{slug}: row {i} {s_col!r}")
        try:
            v = float(row.get(v_col))
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: row {i} {v_col!r} = {row.get(v_col)!r} is not a number") from exc
        if v < 0:
            raise SpecError(f"{slug}: row {i} {v_col!r} is negative; circle area can't show it")
        cv = None
        if c_col and row.get(c_col) is not None:
            try:
                cv = float(row[c_col])
            except (TypeError, ValueError) as exc:
                raise SpecError(f"{slug}: row {i} {c_col!r} = {row[c_col]!r} is not a number") from exc
        items.append({"fips": fips, "abbr": states[fips]["abbr"], "name": states[fips]["name"], "v": v, "c": cv})
    if len({it["fips"] for it in items}) != len(items):
        raise SpecError(f"{slug}: a state appears twice in `data`; give one row per state")
    vmax = max(it["v"] for it in items)
    if vmax <= 0:
        raise SpecError(f"{slug}: every {v_col!r} is zero")

    key_h = 44 if c_col else 0
    plot = ctx.plot_rect(left=24, right=24, top=8, bottom=10 + key_h)
    fit = _geo.Fit(plot, pad=12, align=ctx.opt.get("align", "center"))
    # circles' total area ≈ `fill` share of the map's footprint
    share = float(ctx.opt.get("fill", 0.32))
    total = sum(it["v"] for it in items)
    footprint = (fit.x1 - fit.x0) * (fit.y1 - fit.y0)
    k = math.sqrt(share * footprint / (math.pi * total))  # r = k·sqrt(v)
    rs = Sqrt(vmax, k * math.sqrt(vmax))
    for it in items:
        x, y = fit(*states[it["fips"]]["centroid"])
        it.update(x=x, y=y, x0=x, y0=y, r=rs(it["v"]))
    _relax(items, int(ctx.opt.get("iterations", 240)), pad=1.5)
    for it in items:  # keep inside the plot
        it["x"] = min(max(it["x"], plot.x + it["r"]), plot.x1 - it["r"])
        it["y"] = min(max(it["y"], plot.y + it["r"]), plot.y1 - it["r"])

    classes = None
    if c_col:
        cvals = [it["c"] for it in items if it["c"] is not None]
        if not cvals:
            raise SpecError(f"{slug}: encoding.color = {c_col!r} has no values")
        classes = Classes(ctx, cvals, n=int(ctx.opt.get("classes", 5)), breaks=ctx.opt.get("breaks"),
                          midpoint=ctx.opt.get("midpoint"), slug=slug)
    circles, labels = [], []
    for it in sorted(items, key=lambda q: -q["v"]):
        focus = ctx.is_focus(it["abbr"]) or ctx.is_focus(it["name"])
        if classes is not None:
            fill = classes(it["c"]) if it["c"] is not None else ctx.c("paper-2")
            stroke = ctx.c("accent") if focus else ctx.c("paper")
        else:
            fill = ctx.c("accent") if focus else ctx.alpha("muted", 0.75)
            stroke = ctx.c("paper")
        tip = f"{it['name']}: {ctx.fmt(it['v'])}" + (f" · {c_col} {ctx.fmt(it['c'], 'color_format')}" if it["c"] is not None else "")
        circles.append(svg.el("circle", svg.title(tip), cx=float(it["x"]), cy=float(it["y"]), r=float(it["r"]),
                              fill=fill, stroke=stroke, stroke_width=2.5 if focus and classes else 1,
                              **ctx.area_attrs(it["v"], "size")))
        role = ctx.text_on(fill)
        if textlib.width(it["abbr"], FONT_LABEL, "sans", 600) <= 2 * it["r"] - 4 and it["r"] >= 8:
            two = it["r"] >= 17 and textlib.width(ctx.fmt(it["v"]), FONT_VALUE, "mono") <= 2 * it["r"] - 6
            labels.append(ctx.label(it["x"], it["y"] + (-1 if two else 4), it["abbr"], size=FONT_LABEL, role=role,
                                    anchor="middle"))
            if two:
                labels.append(ctx.mono(it["x"], it["y"] + 12, ctx.fmt(it["v"]), size=FONT_VALUE - 1, role=role,
                                       anchor="middle", weight=500))
        elif textlib.width(it["abbr"], 9, "sans", 600) <= 2 * it["r"] - 2:
            labels.append(ctx.label(it["x"], it["y"] + 3, it["abbr"], size=9, role=role, anchor="middle"))
        for key in (it["abbr"], it["name"], it["fips"]):
            ctx.anchor(key, it["x"], it["y"])
    ctx.add(svg.g(circles, class_="states"))
    ctx.add_overlay(*labels)

    kvals = size_key_values(vmax, cap=0.4)
    title = ctx.opt.get("key_title") or ctx.spec.get("units") or v_col
    kfmt = lambda v: ctx.fmt(v)  # noqa: E731
    kw = 2 * rs(kvals[0]) + 10 + max(textlib.width(kfmt(v), 10, "mono") for v in kvals)
    kw = max(kw, textlib.width(title.upper(), 10, "mono") * 1.15)
    corner = ctx.opt.get("key_corner", "top-left")
    kx = 24 if corner.endswith("left") else ctx.W - 24 - kw
    ky = plot.y + 22 + 2 * rs(kvals[0]) if corner.startswith("top") else plot.y1
    size_key(ctx, kx, ky, rs, kvals, kfmt, title)
    if classes is not None:
        ctitle = ctx.opt.get("color_title") or c_col
        tick = lambda v: ctx.fmt(v, "color_format")  # noqa: E731
        ramp_key(ctx, 24, plot.y1 + 14, classes, ctitle, tick)
