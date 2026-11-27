"""Histogram: one numeric variable binned into equal-width intervals; bar height = count."""
from __future__ import annotations

from .. import axes, stats, svg
from ..ctx import FONT_VALUE, SpecError
from ..scales import Linear
from . import _dist_common as dc

META = {
    "slug": "histogram",
    "name": "Histogram",
    "family": "distribution",
    "encoding": "length (bar height = count per equal-width bin)",
    "best_for": "The shape of one numeric variable: center, spread, skew, gaps and a long tail",
    "read": "Each bar covers an equal slice of the value range; its height is how many observations fall in it. "
            "Tall bars are where values pile up; the long side of the shape is the tail.",
    "why": "Equal-width bins on a zero baseline turn a list of numbers into a shape you can read at a glance, "
           "and a threshold line shows directly how much of the population sits on each side.",
    "watch": "Bin width changes the story: too wide hides a second peak, too narrow turns noise into spikes. "
             "Bins must be equal width and the count axis must start at zero.",
}


def _key(v: float) -> str:
    return f"{round(v, 9):g}"


def render(ctx) -> None:
    dc.require_rows(ctx, 5)
    vals = dc.nums(ctx, "x")
    step = dc.opt_num(ctx, "bin_width", lo=1e-12)
    start = dc.opt_num(ctx, "bin_start")
    if start is not None and start > min(vals):
        raise SpecError(f"histogram: `options.bin_start` = {start:g} is above the smallest value {min(vals):g}")
    bins = stats.histogram(vals, step, start)
    if len(bins) > 120:
        raise SpecError(f"histogram: {len(bins)} bins; raise `options.bin_width` (≤120 bins read as a shape)")
    n = len(vals)
    thr = ctx.opt.get("threshold")
    if thr is not None and (not isinstance(thr, dict) or not isinstance(thr.get("value"), (int, float))):
        raise SpecError('histogram: `options.threshold` must be {"value": <number>, "label": "...", '
                        '"highlight": "above"|"below"}')
    hl = (thr or {}).get("highlight")
    if hl not in (None, "above", "below"):
        raise SpecError(f"histogram: `options.threshold.highlight` = {hl!r}; use \"above\" or \"below\"")
    keys = [_key(b["x0"]) for b in bins]
    dc.check_focus(ctx, keys, "bin (focus a bin by its lower edge, e.g. \"24\")")

    ctx.svg_attrs["baseline-zero"] = "true"
    plot = ctx.plot_rect(left=64, right=32, top=48, bottom=44)
    y = Linear([0, max(b["count"] for b in bins)], [plot.y1, plot.y], zero=True)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - 32
    x = Linear([bins[0]["x0"], bins[-1]["x1"]], [plot.x, plot.x1], nice_ticks=False, count=8)
    axes.y_linear(ctx, y, plot)
    axes.x_linear(ctx, x, plot, grid=False, fmt_key=dc.fkey(ctx, "x"))
    if ctx.opt.get("x_title"):
        axes.axis_title(ctx, ctx.opt["x_title"], plot.x1, plot.y1 + 36, anchor="end")
    dc.y_title(ctx, ctx.opt.get("y_title", "Count"), plot)

    tv = float(thr["value"]) if thr else None
    y0 = y(0)
    for b, k in zip(bins, keys):
        c = b["count"]
        lit = ctx.is_focus(k) or (hl == "above" and b["x0"] >= tv - 1e-9) or (hl == "below" and b["x1"] <= tv + 1e-9)
        xa, xb = x(b["x0"]), x(b["x1"])
        ctx.anchor(k, (xa + xb) / 2, y(c) - 6)
        if c == 0:
            continue
        rng = f"{dc.fmt(ctx, b['x0'], 'x')}–{dc.fmt(ctx, b['x1'], 'x')}"
        ctx.add(svg.el("rect", svg.title(f"{rng}: {c:,} ({c / n:.1%})"), x=float(xa + 0.5), y=float(y(c)),
                       width=float(max(0.5, xb - xa - 1)), height=float(y0 - y(c)),
                       fill=ctx.c("accent") if lit else ctx.c("muted"), **ctx.len_attrs(c, "count", "y")))
    axes.baseline(ctx, plot, y=y0)

    labels = []
    if ctx.opt.get("show_median", True):
        med = stats.quantile(sorted(vals), 0.5)
        labels.append((x(med), f"Median {dc.fmt(ctx, med, 'x')}", "ink", None))
        ctx.anchor("median", x(med), plot.y + 6)
    if thr:
        share_above = sum(1 for v in vals if v >= tv) / n
        share = share_above if hl != "below" else 1 - share_above
        side = "below" if hl == "below" else "above"
        text = f"{thr.get('label', dc.fmt(ctx, tv, 'x'))} · {share:.0%} {side}"
        labels.append((x(tv), text, "link", "4,3"))
        ctx.anchor("threshold", x(tv), plot.y + 6)
    # reference lines run from the top of the plot to the baseline; labels sit in the top margin
    rows = [plot.y - 24, plot.y - 8]
    used = []
    for i, (lx, text, role, dash) in enumerate(sorted(labels, key=lambda t: t[0])):
        ctx.add_overlay(svg.el("line", x1=float(lx), x2=float(lx), y1=float(plot.y - 4), y2=float(y0),
                               stroke=ctx.c(role), stroke_width=1.25, stroke_dasharray=dash))
        w = ctx.label_width([text], size=FONT_VALUE, family="mono", weight=500)
        anchor = "start" if lx + 4 + w <= ctx.W - 24 else "end"
        tx = lx + 4 if anchor == "start" else lx - 4
        x0 = tx if anchor == "start" else tx - w
        row = next((r for r in rows if all(r != ur or x0 > ux1 + 8 or x0 + w < ux0 - 8 for ur, ux0, ux1 in used)),
                   rows[0])
        used.append((row, x0, x0 + w))
        ctx.add_overlay(ctx.mono(tx, row, text, size=FONT_VALUE, role=role, anchor=anchor, weight=500))
