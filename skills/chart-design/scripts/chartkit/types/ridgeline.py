"""Ridgeline: one density curve per group, stacked with a shared x axis and slight overlap."""
from __future__ import annotations

from .. import axes, stats, svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Linear
from . import _dist_common as dc

META = {
    "slug": "ridgeline",
    "name": "Ridgeline plot",
    "family": "distribution",
    "encoding": "position (shared value axis) + height (relative frequency per row)",
    "best_for": "How a distribution shifts across many ordered groups: months, age bands, cohorts, releases",
    "read": "Each row is the distribution of one group on the shared horizontal axis; a peak shows where that "
            "group's values cluster. Read down the rows to see the center move or the spread widen. "
            "The tick under each ridge is its median.",
    "why": "Stacking compact densities lets ten or more groups share one axis without the tangle of overlaid "
           "curves, and the order of rows turns a sequence of distributions into a visible drift.",
    "watch": "Heights are scaled to one shared maximum, so a tall ridge is a concentrated group, not a bigger one. "
             "Order the rows meaningfully (time, rank); random order hides the drift.",
    "size": "doc-tall",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 6)
    groups = dc.grouped(ctx, "group", "x", min_n=5)
    keys = list(groups)
    if len(keys) < 3:
        raise SpecError(f"ridgeline: {len(keys)} groups; ridgelines need 3 or more (use type \"density\" for 1–3)")
    dc.check_focus(ctx, keys, "group")
    sort = dc.opt_choice(ctx, "sort", ("none", "median-desc", "median-asc"), "none")
    med = {k: stats.quantile(sorted(v), 0.5) for k, v in groups.items()}
    if sort != "none":
        keys.sort(key=lambda k: med[k], reverse=sort == "median-desc")
    overlap = dc.opt_num(ctx, "overlap", 1.8, lo=0.5, hi=4)
    adj = dc.opt_num(ctx, "bw_adjust", 1.0, lo=0.1, hi=5)
    bws = {k: stats.silverman_bandwidth(v) * adj for k, v in groups.items()}
    allv = [v for vs in groups.values() for v in vs]
    hb = max(bws.values())
    lo, hi = min(allv) - 2.5 * hb, max(allv) + 2.5 * hb
    dom = ctx.opt.get("domain")
    if dom is not None:
        if not isinstance(dom, list) or len(dom) != 2:
            raise SpecError("ridgeline: `options.domain` must be [min, max] (either may be null)")
        if any(d is not None and (isinstance(d, bool) or not isinstance(d, (int, float))) for d in dom):
            raise SpecError(f"ridgeline: `options.domain` = {dom!r}; each end must be a number or null")
        lo = lo if dom[0] is None else max(lo, float(dom[0]))
        hi = hi if dom[1] is None else min(hi, float(dom[1]))
    left = 24 + ctx.label_width(keys) + 14
    plot = ctx.plot_rect(left=left, right=40, top=20, bottom=44)
    x = Linear([lo, hi], [plot.x, plot.x1], count=8)
    # run the curves across the whole (nice) axis, still inside any `domain` clip
    if dom is None or dom[0] is None:
        lo = x.d0
    if dom is None or dom[1] is None:
        hi = x.d1
    xs = stats.linspace(lo, hi, 220)
    curves = {k: stats.kde(groups[k], xs, bws[k]) for k in keys}
    dmax = max(max(c) for c in curves.values())
    n = len(keys)
    step = plot.h / (n - 1 + overlap)
    ridge_h = overlap * step
    axes.x_linear(ctx, x, plot, grid=True, fmt_key=dc.fkey(ctx, "x"))
    if ctx.opt.get("x_title"):
        axes.axis_title(ctx, ctx.opt["x_title"], plot.x1, plot.y1 + 36, anchor="end")

    for i, k in enumerate(keys):  # top row first, so lower ridges overlap the ones behind them
        base = plot.y + ridge_h + i * step
        focal = ctx.is_focus(k)
        role = "accent" if focal else "muted"
        pts = [(x(a), base - d / dmax * ridge_h) for a, d in zip(xs, curves[k])]
        area = [(pts[0][0], base)] + pts + [(pts[-1][0], base)]
        d = svg.path_d(area, close=True)
        s = sorted(groups[k])
        tip = (f"{k}: median {dc.fmt(ctx, med[k], 'x')}, middle half {dc.fmt(ctx, stats.quantile(s, .25), 'x')}–"
               f"{dc.fmt(ctx, stats.quantile(s, .75), 'x')}, n={len(s)}")
        out = [svg.el("path", d=d, fill=ctx.c("paper")),
               svg.el("path", svg.title(tip), d=d, fill=ctx.alpha(role, 0.30 if focal else 0.16)),
               svg.el("path", d=svg.path_d(pts), fill="none", stroke=ctx.c(role), stroke_width=2 if focal else 1.25,
                      stroke_linejoin="round"),
               svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(base), y2=float(base),
                      stroke=ctx.c("rule-solid"), stroke_width=0.75)]
        dm = stats.kde(groups[k], [med[k]], bws[k])[0] / dmax * ridge_h
        out.append(svg.el("line", x1=float(x(med[k])), x2=float(x(med[k])), y1=float(base), y2=float(base - dm),
                          stroke=ctx.c("ink" if not focal else "accent"), stroke_width=1.25,
                          stroke_dasharray="3,2"))
        ctx.add(svg.g(out))
        ctx.add(ctx.label(plot.x - 10, base - 2, str(k), size=FONT_LABEL, role="accent" if focal else "ink",
                          anchor="end"))
        if focal:
            ctx.add_overlay(ctx.mono(x(med[k]) + 5, base - 5, f"median {dc.fmt(ctx, med[k], 'x')}",
                                     size=FONT_VALUE, role="accent", weight=500))
        j = max(range(len(pts)), key=lambda t: -pts[t][1])
        ctx.anchor(k, pts[j][0], pts[j][1])
        p90 = stats.quantile(s, 0.9)
        ctx.anchor(f"{k} p90", x(p90), base - stats.kde(groups[k], [p90], bws[k])[0] / dmax * ridge_h)
