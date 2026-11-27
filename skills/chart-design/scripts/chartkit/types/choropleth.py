"""Choropleth: US states shaded by a RATE on a classed sequential ramp (rule 11 / I7)."""
from __future__ import annotations

from .. import svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from . import _geo
from ._rel_keys import Classes, key_width, ramp_key

META = {
    "slug": "choropleth",
    "name": "Choropleth map",
    "family": "map",
    "encoding": "color (sequential lightness)",
    "best_for": "The geographic pattern of a rate (per capita, per area, a percentage) across US states",
    "read": "Darker states have a higher rate; the key under the map gives each shade's range. Hatched states have no data.",
    "why": "When the question is where, the map shows regional clusters no table can. Shading a rate (not a count) keeps big states from winning just by being big.",
    "watch": "Color lightness is the least precise encoding (Cleveland rank 7) and large, empty states dominate the eye. Never map raw counts; pair with a sorted dot plot when exact rank matters.",
}

RULE_11 = ("rule 11 (choropleths map rates, never raw counts on regions of unequal size): divide each "
           "value by population or area first, then set `options.normalized: true` to confirm the "
           "values are rates")


def render(ctx) -> None:
    slug = META["slug"]
    if ctx.opt.get("normalized") is not True:
        raise SpecError(f"{slug}: `options.normalized` must be true. {RULE_11}. For raw counts use a "
                        f"bubble map (type-bubble-map.md) or a cartogram (type-cartogram.md).")
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError(f"{slug}: `data` must be a non-empty list of rows like {{\"state\": \"CA\", \"rate\": 0.12}}")
    s_col = ctx.field("region")
    v_col = ctx.field("value")
    vals: dict[str, float] = {}
    for i, row in enumerate(ctx.data):
        fips = _geo.lookup(row.get(s_col), f"{slug}: row {i} {s_col!r}")
        v = row.get(v_col)
        if v is None:
            continue
        try:
            vals[fips] = float(v)
        except (TypeError, ValueError) as exc:
            raise SpecError(f"{slug}: row {i} {v_col!r} = {v!r} is not a number") from exc
    if not vals:
        raise SpecError(f"{slug}: no state has a value")
    states = _geo.states()
    midpoint = ctx.opt.get("midpoint")
    classes = Classes(ctx, list(vals.values()), n=int(ctx.opt.get("classes", 5)), breaks=ctx.opt.get("breaks"),
                      midpoint=midpoint, slug=slug)
    tick = ctx.tick_fmt(classes.step)
    no_data = [f for f in states if f not in vals]

    key_h = 44
    plot = ctx.plot_rect(left=24, right=24, top=8, bottom=key_h)
    fit = _geo.Fit(plot, align=ctx.opt.get("align", "left" if ctx.spec.get("annotations") else "center"))
    pat_id = ctx.uid("nodata")
    hatch = svg.el("pattern", svg.el("path", d="M0,6 L6,0", stroke=ctx.c("rule-solid"), stroke_width=1),
                   id=pat_id, width=6, height=6, patternUnits="userSpaceOnUse")
    ctx.add(svg.el("defs", hatch))
    no_data_fill = f"url(#{pat_id})"

    def fill(fips, s):
        return classes(vals[fips]) if fips in vals else no_data_fill

    def tip(fips, s):
        return f"{s['name']}: {ctx.fmt(vals[fips])}" if fips in vals else f"{s['name']}: no data"

    def extra(fips, s):
        return {"data_v": f"{vals[fips]:g}"} if fips in vals else {"data_nodata": "true"}

    ctx.add(_geo.state_paths(ctx, fit, fill, stroke_role="paper", stroke_width=0.75, title_for=tip, extra_for=extra))

    # focus: accent outline drawn on top; value label at the centroid
    focus_ids = []
    for f in ctx.focus:
        fips = _geo.lookup(f, f"{slug}: focus")
        focus_ids.append(fips)
    if focus_ids:
        ctx.add(svg.g([svg.el("path", d=states[f]["path"], fill="none", stroke=ctx.c("accent"), stroke_width=2.25,
                              vector_effect="non-scaling-stroke", stroke_linejoin="round") for f in focus_ids],
                      transform=fit.transform, class_="focus"))
    for fips, s in states.items():
        cx, cy = fit(*s["centroid"])
        for key in (fips, s["abbr"], s["name"]):
            ctx.anchor(key, cx, cy)
    for fips in focus_ids:
        s = states[fips]
        cx, cy = fit(*s["centroid"])
        f = fill(fips, s) if fips in vals else ctx.c("paper")
        role = ctx.text_on(f)
        ctx.add_overlay(ctx.label(cx, cy - 2, s["abbr"], size=FONT_LABEL, role=role, anchor="middle"))
        val = ctx.fmt(vals[fips]) if fips in vals else "no data"
        ctx.add_overlay(ctx.mono(cx, cy + 11, val, size=FONT_VALUE, role=role, anchor="middle", weight=500))

    title = ctx.opt.get("key_title") or ctx.spec.get("units") or v_col
    kw = key_width(classes, tick, no_data=bool(no_data))
    kx = max(24.0, min(fit.x1 - kw, ctx.W - 24 - kw))
    ramp_key(ctx, kx, plot.y1 + 14, classes, title, tick, no_data_fill=no_data_fill if no_data else None)
    if midpoint is not None:
        ctx.svg_attrs["midpoint"] = f"{float(midpoint):g}"
