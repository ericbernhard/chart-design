"""Violin plot: a mirrored density per group, with the middle half and median drawn inside."""
from __future__ import annotations

from .. import stats, svg
from ..ctx import FONT_VALUE
from . import _dist_common as dc

META = {
    "slug": "violin",
    "name": "Violin plot",
    "family": "distribution",
    "encoding": "position (value axis) + width (relative frequency)",
    "best_for": "Comparing distribution shape across groups when a box would hide two peaks or a skew",
    "read": "Each violin is a density curve mirrored around its center: wide where values are common, thin where rare. "
            "The dark bar inside spans the middle half of the values; the dot is the median.",
    "why": "It keeps the box plot's shared axis and median but shows shape, so a group that splits into two "
           "populations is visible instead of averaged into one wide box.",
    "watch": "Violins are trimmed to the observed range; smoothing still blurs small groups (under ~30 values, "
             "show the points instead). Width compares shape, not counts, unless `scale` is \"count\".",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 5)
    groups = dc.grouped(ctx, "x", "y", min_n=5)
    keys = list(groups)
    dc.check_focus(ctx, keys, "group")
    summ = {k: stats.five_number(v) for k, v in groups.items()}
    sort = dc.opt_choice(ctx, "sort", ("none", "median-desc", "median-asc"), "none")
    if sort != "none":
        keys.sort(key=lambda k: summ[k]["median"], reverse=sort == "median-desc")
    scale = dc.opt_choice(ctx, "scale", ("area", "count", "width"), "area")
    adj = dc.opt_num(ctx, "bw_adjust", 1.0, lo=0.1, hi=5)
    orient = dc.opt_choice(ctx, "orientation", ("vertical", "horizontal"),
                           "horizontal" if len(keys) > 7 or ctx.label_width(keys) > 110 else "vertical")
    allv = [v for vs in groups.values() for v in vs]
    fr = dc.CatFrame(ctx, keys, allv, horizontal=orient == "horizontal", value_title=ctx.opt.get("value_title"),
                     counts={k: len(groups[k]) for k in keys}, padding_inner=0.15)
    band = fr.band
    half_max = band.bandwidth / 2

    dens = {}
    for k, vs in groups.items():
        s = sorted(vs)
        grid = stats.linspace(s[0], s[-1], 90)
        d = stats.kde(s, grid, stats.silverman_bandwidth(s) * adj)
        if scale == "count":
            d = [x * len(s) for x in d]
        dens[k] = (grid, d)
    gmax = max(max(d) for _, d in dens.values())
    for k in keys:
        grid, d = dens[k]
        s, c, focal = summ[k], band.center(k), ctx.is_focus(k)
        role = "accent" if focal else "muted"
        norm = max(d) if scale == "width" else gmax
        right = [fr.pt(c + w / norm * half_max, v) for v, w in zip(grid, d)]
        left = [fr.pt(c - w / norm * half_max, v) for v, w in zip(reversed(grid), reversed(d))]
        tip = (f"{k}: median {dc.fmt(ctx, s['median'], 'y')}, middle half {dc.fmt(ctx, s['q1'], 'y')}–"
               f"{dc.fmt(ctx, s['q3'], 'y')}, range {dc.fmt(ctx, s['min'], 'y')}–{dc.fmt(ctx, s['max'], 'y')}, "
               f"n={s['n']}")
        out = [svg.el("path", svg.title(tip), d=svg.path_d(right + left, close=True),
                      fill=ctx.alpha(role, 0.24 if focal else 0.14), stroke=ctx.c(role),
                      stroke_width=1.75 if focal else 1.25, stroke_linejoin="round")]
        out.append(fr.seg(c, s["lo"], c, s["hi"], stroke=ctx.c("ink"), stroke_width=1))
        out.append(fr.rect(c - 3, c + 3, s["q1"], s["q3"], fill=ctx.c("ink")))
        mx, my = fr.pt(c, s["median"])
        out.append(svg.el("circle", cx=float(mx), cy=float(my), r=3.2, fill=ctx.c("paper"), stroke=ctx.c("ink"),
                          stroke_width=1))
        ctx.add(svg.g(out))
        lab = dc.fmt(ctx, s["median"], "y")
        # median label just outside the violin's edge at the median, so it never crosses the outline
        dm = stats.kde(groups[k], [s["median"]], stats.silverman_bandwidth(sorted(groups[k])) * adj)[0]
        hw = (dm * (len(groups[k]) if scale == "count" else 1)) / norm * half_max
        if fr.horizontal:
            ctx.add_overlay(ctx.mono(mx, c - hw - 6, lab, size=FONT_VALUE, role=role, anchor="middle", weight=500))
            ctx.anchor(k, fr.v(s["max"]) + 8, c)
        else:
            ctx.add_overlay(ctx.mono(c + max(hw, 6) + 6, my + 4, lab, size=FONT_VALUE, role=role, weight=500))
            # anchor at the violin's widest point on its right edge
            j = max(range(len(d)), key=d.__getitem__)
            ctx.anchor(k, right[j][0] + 4, right[j][1])
