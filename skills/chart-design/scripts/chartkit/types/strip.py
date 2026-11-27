"""Strip plot: every observation as a jittered dot along one value axis, one strip per group."""
from __future__ import annotations

from .. import stats, svg
from ..ctx import FONT_LABEL, FONT_VALUE
from . import _dist_common as dc

META = {
    "slug": "strip",
    "name": "Strip plot",
    "family": "distribution",
    "encoding": "position (one dot per observation)",
    "best_for": "Showing every individual value per group when n is small enough to see each one (≈10–150 per group)",
    "read": "Each dot is one observation; dots are spread across the strip only to stop them overlapping, so the "
            "cross-strip position means nothing. The short dark bar is the group median.",
    "why": "Nothing is summarized away: clusters, gaps and the one unusual case are visible, and the focal "
           "observation can be named in place.",
    "watch": "Past a few hundred dots per strip they merge into a smear: switch to a violin or box plot. "
             "Jitter is for legibility only; never read meaning into it.",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 3)
    groups_v = dc.grouped(ctx, "x", "y")
    gk = dc.strs(ctx, "x")
    vals = dc.nums(ctx, "y")
    labels = dc.strs(ctx, "label") if ctx.enc.get("label") else [None] * len(vals)
    keys = list(groups_v)
    dc.check_focus(ctx, keys + [l for l in labels if l], "group or point label")
    sort = dc.opt_choice(ctx, "sort", ("none", "median-desc", "median-asc"), "none")
    med = {k: stats.quantile(sorted(v), 0.5) for k, v in groups_v.items()}
    if sort != "none":
        keys.sort(key=lambda k: med[k], reverse=sort == "median-desc")
    orient = dc.opt_choice(ctx, "orientation", ("vertical", "horizontal"), "horizontal")
    fr = dc.CatFrame(ctx, keys, vals, horizontal=orient == "horizontal", value_title=ctx.opt.get("value_title"),
                     counts={k: len(groups_v[k]) for k in keys}, padding_inner=0.25)
    band = fr.band
    jit = dc.opt_num(ctx, "jitter", 0.7, lo=0, hi=1) * band.bandwidth
    rng = stats.seeded(int(dc.opt_num(ctx, "seed", 7)))
    r = dc.opt_num(ctx, "radius", 3.5 if len(vals) <= 400 else 2.5, lo=1, hi=8)
    pl = fr.plot
    placer = dc.Placer(dc.Rect(pl.x, pl.y - 30, pl.w, pl.h + 30))
    focal_pts, out = [], []
    for k, v, lab in zip(gk, vals, labels):
        c = band.center(k) + (rng.random() - 0.5) * jit
        px, py = fr.pt(c, v)
        placer.block_point(px, py, r)
        name = f"{lab} ({k})" if lab else k
        if ctx.is_focus(lab) or ctx.is_focus(k):
            focal_pts.append((px, py, lab or k, v, ctx.is_focus(lab)))
            continue
        out.append(svg.el("circle", svg.title(f"{name}: {dc.fmt(ctx, v, 'y')}"), cx=float(px), cy=float(py),
                          r=float(r), fill=ctx.alpha("muted", 0.55), stroke=ctx.c("paper"), stroke_width=0.75))
        if lab:
            ctx.anchor(lab, px, py)
    ctx.add(svg.g(out))
    # median bars: short ink rule across each strip, value labelled at its end
    for k in keys:
        c, half = band.center(k), band.bandwidth * 0.5
        role = "accent" if ctx.is_focus(k) else "ink"
        ctx.add(fr.seg(c - half, med[k], c + half, med[k], svg.title(f"{k} median: {dc.fmt(ctx, med[k], 'y')}"),
                       stroke=ctx.c(role), stroke_width=2.5))
        ex, ey = fr.pt(c - half - 3, med[k])
        lab = f"median {dc.fmt(ctx, med[k], 'y')}"
        lrole = "accent" if role == "accent" else "muted"
        if fr.horizontal:
            ctx.add_overlay(ctx.mono(ex, ey + 1, lab, size=FONT_VALUE - 1, role=lrole, anchor="middle", weight=500))
            placer.block(ex - 40, ey - 10, ex + 40, ey + 2)
        else:
            rx, ry = fr.pt(c + half + 4, med[k])
            ctx.add_overlay(ctx.mono(rx, ry + 4, dc.fmt(ctx, med[k], "y"), size=FONT_VALUE - 1, role=lrole,
                                     weight=500))
        ctx.anchor(k, *fr.pt(c + half + 6, med[k]))
    for px, py, name, v, is_point in focal_pts:
        ctx.add(svg.el("circle", svg.title(f"{name}: {dc.fmt(ctx, v, 'y')}"), cx=float(px), cy=float(py),
                       r=float(r + 1.5), fill=ctx.c("accent"), stroke=ctx.c("paper"), stroke_width=1))
        ctx.anchor(name, px, py)
        if is_point:
            got = placer.place(px, py, name, size=FONT_LABEL, r=r + 2, force=True)
            anchor, tx, ty = got
            ctx.add_overlay(ctx.label(tx, ty, name, size=FONT_LABEL, role="accent", anchor=anchor))
