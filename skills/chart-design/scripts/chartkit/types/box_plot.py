"""Box plot: Tukey five-number summary per group (median, quartiles, 1.5×IQR whiskers, outliers)."""
from __future__ import annotations

from .. import stats, svg
from ..ctx import FONT_VALUE
from . import _dist_common as dc

META = {
    "slug": "box-plot",
    "name": "Box plot",
    "family": "distribution",
    "encoding": "position (median, quartiles and whiskers on a common scale)",
    "best_for": "Comparing the center and spread of one numeric variable across a handful of groups",
    "read": "The thick line is the median; the box spans the middle half of the values (25th to 75th percentile); "
            "whiskers reach the furthest values within 1.5 box-lengths; circles beyond them are outliers.",
    "why": "Five numbers per group on one shared axis make medians, spreads and outliers comparable across groups "
           "in a way a row of means or bars never can.",
    "watch": "A box hides shape: two peaks, or a cluster at the edge, look like one wide box. Overlay the points "
             "(`show_points`) under ~100 per group, or switch to a violin when the shape matters.",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 3)
    groups = dc.grouped(ctx, "x", "y", min_n=3)
    keys = list(groups)
    dc.check_focus(ctx, keys, "group")
    summ = {k: stats.five_number(v) for k, v in groups.items()}
    sort = dc.opt_choice(ctx, "sort", ("none", "median-desc", "median-asc"), "none")
    if sort != "none":
        keys.sort(key=lambda k: summ[k]["median"], reverse=sort == "median-desc")
    long_labels = ctx.label_width(keys) > 110
    orient = dc.opt_choice(ctx, "orientation", ("vertical", "horizontal"),
                           "horizontal" if len(keys) > 7 or long_labels else "vertical")
    allv = [v for vs in groups.values() for v in vs]
    fr = dc.CatFrame(ctx, keys, allv, horizontal=orient == "horizontal", value_title=ctx.opt.get("value_title"),
                     counts={k: len(groups[k]) for k in keys})
    band = fr.band
    bw = min(band.bandwidth * 0.55, 64)
    rng = stats.seeded(int(dc.opt_num(ctx, "seed", 7)))
    show_points = bool(ctx.opt.get("show_points", False))
    for k in keys:
        s, c, focal = summ[k], band.center(k), ctx.is_focus(k)
        role = "accent" if focal else "muted"
        col = ctx.c(role)
        out = []
        if show_points:
            for v in groups[k]:
                px, py = fr.pt(c + (rng.random() - 0.5) * bw * 1.25, v)
                out.append(svg.el("circle", svg.title(f"{k}: {dc.fmt(ctx, v, 'y')}"), cx=float(px), cy=float(py),
                                  r=2.2, fill=ctx.alpha(role, 0.45)))
        out.append(fr.seg(c, s["lo"], c, s["q1"], stroke=col, stroke_width=1.25))
        out.append(fr.seg(c, s["q3"], c, s["hi"], stroke=col, stroke_width=1.25))
        for w in (s["lo"], s["hi"]):
            out.append(fr.seg(c - bw * 0.22, w, c + bw * 0.22, w, stroke=col, stroke_width=1.25))
        tip = (f"{k}: median {dc.fmt(ctx, s['median'], 'y')}, middle half {dc.fmt(ctx, s['q1'], 'y')}–"
               f"{dc.fmt(ctx, s['q3'], 'y')}, whiskers {dc.fmt(ctx, s['lo'], 'y')}–{dc.fmt(ctx, s['hi'], 'y')}, "
               f"n={s['n']}")
        out.append(fr.rect(c - bw / 2, c + bw / 2, s["q1"], s["q3"], svg.title(tip),
                           fill=ctx.alpha(role, 0.16 if focal else 0.10), stroke=col, stroke_width=1.5))
        out.append(fr.seg(c - bw / 2, s["median"], c + bw / 2, s["median"], stroke=col, stroke_width=3))
        if not show_points:
            for v in s["outliers"]:
                px, py = fr.pt(c, v)
                out.append(svg.el("circle", svg.title(f"{k} outlier: {dc.fmt(ctx, v, 'y')}"), cx=float(px),
                                  cy=float(py), r=3, fill=ctx.c("paper"), stroke=col, stroke_width=1.25))
        ctx.add(svg.g(out))
        # median value label beside the box
        mx, my = fr.pt(c + bw / 2 + 6, s["median"])
        if fr.horizontal:
            mx, my = fr.v(s["median"]), c - bw / 2 - 6
            ctx.add_overlay(ctx.mono(mx, my, dc.fmt(ctx, s["median"], "y"), size=FONT_VALUE, role=role,
                                     anchor="middle", weight=500))
            ctx.anchor(k, fr.v(max(s["hi"], *(s["outliers"] or [s["hi"]]))) + 8, c)
        else:
            ctx.add_overlay(ctx.mono(mx, my + 4, dc.fmt(ctx, s["median"], "y"), size=FONT_VALUE, role=role,
                                     weight=500))
            ctx.anchor(k, c, fr.v(max(s["hi"], *(s["outliers"] or [s["hi"]]))) - 8)
