"""Density plot: a smoothed (Gaussian KDE) distribution of one numeric variable, optionally per group."""
from __future__ import annotations

from .. import axes, stats, svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Linear
from . import _dist_common as dc

META = {
    "slug": "density",
    "name": "Density plot",
    "family": "distribution",
    "encoding": "position (curve height = relative frequency)",
    "best_for": "The shape of one numeric variable, or two or three groups compared on the same axis",
    "read": "The curve rises where values are common and falls where they are rare. Each curve encloses the same "
            "area, so compare shapes and positions, not heights in absolute terms. Dashed ticks mark medians.",
    "why": "A smoothed curve shows shape without bin-edge artefacts, and two or three curves overlay cleanly on one "
           "axis where overlapping histograms would turn into mud.",
    "watch": "Smoothing invents density past the data's edges: clip impossible values (negative times) with "
             "`domain`. Bandwidth is a choice like bin width. Past three groups, use a ridgeline.",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 5)
    if ctx.enc.get("group"):
        groups = dc.grouped(ctx, "group", "x", min_n=5)
    else:
        groups = {ctx.opt.get("series_label", ctx.field("x")): dc.nums(ctx, "x")}
    if len(groups) > 4:
        raise SpecError(f"density: {len(groups)} groups overlap into noise; use type \"ridgeline\" (or ≤4 groups)")
    keys = list(groups)
    dc.check_focus(ctx, keys, "group")
    any_focus = bool(ctx.focus)
    bw_opt = dc.opt_num(ctx, "bandwidth", lo=1e-12)
    adj = dc.opt_num(ctx, "bw_adjust", 1.0, lo=0.1, hi=5)
    bws = {k: (bw_opt or stats.silverman_bandwidth(v) * adj) for k, v in groups.items()}
    allv = [v for vs in groups.values() for v in vs]
    lo, hi = min(allv) - 2.5 * max(bws.values()), max(allv) + 2.5 * max(bws.values())
    dom = ctx.opt.get("domain")
    if dom is not None:
        if not isinstance(dom, list) or len(dom) != 2:
            raise SpecError("density: `options.domain` must be [min, max] (either may be null)")
        if any(d is not None and (isinstance(d, bool) or not isinstance(d, (int, float))) for d in dom):
            raise SpecError(f"density: `options.domain` = {dom!r}; each end must be a number or null")
        lo = lo if dom[0] is None else max(lo, float(dom[0]))
        hi = hi if dom[1] is None else min(hi, float(dom[1]))
    xs = stats.linspace(lo, hi, 220)
    curves = {k: stats.kde(v, xs, bws[k]) for k, v in groups.items()}
    dmax = max(max(c) for c in curves.values())

    plot = ctx.plot_rect(left=40, right=32, top=56, bottom=44)
    x = Linear([lo, hi], [plot.x, plot.x1], count=8)
    y = Linear([0, dmax * 1.08], [plot.y1, plot.y], nice_ticks=False, zero=True)
    axes.x_linear(ctx, x, plot, grid=False, fmt_key=dc.fkey(ctx, "x"))
    if ctx.opt.get("x_title"):
        axes.axis_title(ctx, ctx.opt["x_title"], plot.x1, plot.y1 + 36, anchor="end")
    axes.axis_title(ctx, ctx.opt.get("y_title", "Share of observations (density)"), plot.x, plot.y - 30)

    placer = dc.Placer(dc.Rect(plot.x, plot.y - 44, plot.w, plot.h + 44))
    # draw non-focal first so the focal curve sits on top
    order = sorted(range(len(keys)), key=lambda i: ctx.is_focus(keys[i]))
    info = {}
    for i in order:
        k = keys[i]
        role = dc.group_role(ctx, k, i, len(keys), any_focus)
        focal = ctx.is_focus(k)
        c = curves[k]
        pts = [(x(a), y(d)) for a, d in zip(xs, c)]
        area = [(pts[0][0], y(0))] + pts + [(pts[-1][0], y(0))]
        ctx.add(svg.el("path", d=svg.path_d(area, close=True),
                       fill=ctx.alpha(role, 0.28 if focal else 0.12 if role == "muted" else 0.2), stroke="none"))
        ctx.add(svg.el("path", svg.title(f"{k}: n={len(groups[k])}, bandwidth {bws[k]:.3g}"),
                       d=svg.path_d(pts), fill="none", stroke=ctx.c(role), stroke_width=2.5 if focal else 1.75,
                       stroke_linejoin="round"))
        placer.block_path(pts, every=8, r=2)
        s = sorted(groups[k])
        med, p95 = stats.quantile(s, 0.5), stats.quantile(s, 0.95)
        dm = stats.kde(groups[k], [med], bws[k])[0]
        ctx.add(svg.el("line", svg.title(f"{k} median: {dc.fmt(ctx, med, 'x')}"), x1=float(x(med)), x2=float(x(med)),
                       y1=float(y(0)), y2=float(y(dm)), stroke=ctx.c(role), stroke_width=1.25, stroke_dasharray="3,3"))
        if ctx.opt.get("rug", len(groups) == 1 and len(s) <= 300):
            ctx.add(svg.g([svg.el("line", x1=float(x(v)), x2=float(x(v)), y1=float(y(0)), y2=float(y(0) - 6),
                                  stroke=ctx.c(role), stroke_width=0.75, stroke_opacity=0.6) for v in s]))
        j = max(range(len(c)), key=c.__getitem__)
        ctx.anchor(k, pts[j][0], pts[j][1])
        ctx.anchor(f"{k} median", x(med), y(dm))
        ctx.anchor(f"{k} p95", x(p95), y(stats.kde(groups[k], [p95], bws[k])[0]))
        info[k] = (med, pts[j], role, focal)
    axes.baseline(ctx, plot, y=y(0))
    # direct labels at each peak: the group name, the median beneath it
    for k in sorted(keys, key=lambda kk: not ctx.is_focus(kk)):
        med, (px, py), role, focal = info[k]
        name, sub = str(k), f"median {dc.fmt(ctx, med, 'x')}"
        w = max(ctx.label_width([name]), ctx.label_width([sub], size=FONT_VALUE, family="mono", weight=500))
        h = FONT_LABEL + FONT_VALUE + 6
        x0, y0 = placer.place_box(px, py, w, h, r=2, force=True)
        ctx.add_overlay(ctx.label(x0, y0 + FONT_LABEL, name, size=FONT_LABEL, role=role))
        ctx.add_overlay(ctx.mono(x0, y0 + h - 2, sub, size=FONT_VALUE, role="accent" if focal else "muted",
                                 weight=500))
