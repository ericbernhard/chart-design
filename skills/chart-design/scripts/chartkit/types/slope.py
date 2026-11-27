"""Slope chart: each entity's value at two points in time, joined by a line."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, SpecError
from ..scales import Linear, parse_date
from . import _evo_common as evo

META = {
    "slug": "slope",
    "name": "Slope chart",
    "family": "evolution",
    "encoding": "position + slope",
    "best_for": "How each of several items changed between exactly two points in time (before/after, last year/this year)",
    "read": "Each line joins an item's value at the first period (left) to its value at the second (right). Up-slopes improved, down-slopes fell; steeper means a bigger change. Values are printed at both ends.",
    "why": "With only two time points, a line chart wastes space and a grouped bar hides the change. The slope makes direction and size of change pre-attentive, and the shared scale keeps every end comparable.",
    "watch": "Only two points: whatever happened in between is invisible, so don't imply a straight path. When the scale floor isn't zero the slopes look steeper; the chart says so under the left column.",
}


def _periods(ctx, xcol: str) -> list[str]:
    seen = []
    for row in ctx.data:
        p = str(row.get(xcol))
        if p not in seen:
            seen.append(p)
    if len(seen) != 2:
        raise SpecError(f"slope: encoding.x = {xcol!r} must hold exactly two periods (found {len(seen)}: "
                        f"{', '.join(seen[:5])}); for more points use multi-line")
    try:
        seen.sort(key=parse_date)
    except (TypeError, ValueError):
        pass  # non-date labels such as "Before"/"After" keep their data order
    return seen


def render(ctx) -> None:
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError("slope: `data` must be a non-empty list of rows")
    xcol, ycol, scol = ctx.field("x"), ctx.field("y"), ctx.field("series")
    p0, p1 = _periods(ctx, xcol)
    vals: dict[str, dict[str, float]] = {}
    for i, row in enumerate(ctx.data):
        k, p, v = str(row.get(scol)), str(row.get(xcol)), row.get(ycol)
        try:
            v = float(v)
        except (TypeError, ValueError) as exc:
            raise SpecError(f"slope: row {i} column {ycol!r} = {v!r} is not numeric") from exc
        if p in vals.setdefault(k, {}):
            raise SpecError(f"slope: {k!r} has two rows for {p}")
        vals[k][p] = v
    keys = [k for k in vals if p0 in vals[k] and p1 in vals[k]]
    missing = [k for k in vals if k not in keys]
    if missing:
        raise SpecError(f"slope: {missing[0]!r} lacks a value for one period; every item needs both {p0} and {p1}")
    colors = evo.palette_or_muted(ctx, keys)
    zero = ctx.opt.get("zero", True)

    lw = max(textlib.width(f"{k} {ctx.fmt(vals[k][p0])}", FONT_LABEL, "sans", 600) for k in keys) + 8
    rw = max(textlib.width(f"{ctx.fmt(vals[k][p1])} {k}", FONT_LABEL, "sans", 600) for k in keys) + 8
    plot = ctx.plot_rect(left=24, right=24, top=48, bottom=24)
    span = min(ctx.opt.get("span", 460), plot.w - lw - rw - 24)
    if span < 160:
        raise SpecError("slope: labels leave too little room between the columns; shorten item names "
                        "or use a wider `size` (doc-wide)")
    free = plot.w - lw - rw - span
    xa = plot.x + lw + free / 2
    xb = xa + span
    allv = [v for k in keys for v in vals[k].values()]
    y = Linear([min(allv), max(allv)], [plot.y1, plot.y], zero=zero)
    ctx.svg_attrs["baseline-zero"] = "true" if y.includes_zero else "false"

    for xx, p in ((xa, p0), (xb, p1)):
        ctx.add(svg.el("line", x1=float(xx), x2=float(xx), y1=float(plot.y - 8), y2=float(plot.y1),
                       stroke=ctx.c("rule-solid"), stroke_width=1))
        ctx.add(ctx.label(xx, plot.y - 20, p, size=FONT_LABEL, role="ink", anchor="middle", weight=600))
    if not y.includes_zero:
        ctx.add(ctx.mono(xa, plot.y1 + 16, f"scale floor {ctx.fmt(y.d0)}, not 0", size=9, role="soft",
                         anchor="middle"))

    order = sorted(keys, key=lambda k: ctx.is_focus(k))
    for k in order:
        a, b = vals[k][p0], vals[k][p1]
        col = colors[k]
        width = 2.5 if ctx.is_focus(k) else (1.5 if ctx.focus else 2)
        change = b - a
        tip = f"{k}: {a:,.10g} → {b:,.10g} ({'+' if change >= 0 else '−'}{abs(change):,.10g})"
        ctx.add(svg.el("line", svg.title(tip), x1=float(xa), y1=float(y(a)), x2=float(xb), y2=float(y(b)),
                       stroke=col, stroke_width=width, stroke_linecap="round"))
        for xx, v in ((xa, a), (xb, b)):
            ctx.add(svg.el("circle", svg.title(tip), cx=float(xx), cy=float(y(v)),
                           r=4 if ctx.is_focus(k) else 3, fill=col, stroke=ctx.c("paper"), stroke_width=1,
                           data_v=f"{v:g}"))
        ctx.anchor(k, xb, y(b))
        ctx.anchor(f"{k}:{p0}", xa, y(a))
        ctx.anchor(f"{k}:{p1}", xb, y(b))
        ctx.anchor(f"{k}:change", (xa + xb) / 2, (y(a) + y(b)) / 2)

    gap = FONT_LABEL + 3
    for side, xx, p in (("l", xa, p0), ("r", xb, p1)):
        want = [y(vals[k][p]) + 4 for k in keys]
        got = evo.spread(want, gap, plot.y + 4, plot.y1 + 8)
        for k, w, g in zip(keys, want, got):
            col = colors[k]
            tx = xx - 10 if side == "l" else xx + 10
            if abs(g - w) > 2:
                ctx.add(svg.el("line", x1=float(xx + (-4 if side == "l" else 4)), y1=float(w - 4),
                               x2=float(tx + (2 if side == "l" else -2)), y2=float(g - 4),
                               stroke=ctx.c("rule-solid"), stroke_width=1))
            if side == "l":
                ctx.add_overlay(evo.name_value(ctx, tx, g, k, ctx.fmt(vals[k][p]), col, anchor="end"))
            else:
                ctx.add_overlay(evo.name_value(ctx, tx, g, k, ctx.fmt(vals[k][p]), col, value_first=True))
