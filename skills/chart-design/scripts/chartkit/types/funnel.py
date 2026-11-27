"""Funnel chart: stage counts as centred bars whose width is the count, with stage-to-stage conversion."""
from __future__ import annotations

from .. import axes, svg
from .. import fmt as fmtlib
from .. import text as textlib
from ..ctx import FONT_VALUE, SpecError
from ..scales import Band

META = {
    "slug": "funnel",
    "name": "Funnel chart",
    "family": "process",
    "encoding": "length (centred bars)",
    "best_for": "How many people or items survive each stage of an ordered process, and where most are lost",
    "read": "Stages run top to bottom in process order. Each bar's width is the count reaching that stage, centred so the narrowing is visible. The right column gives the share that moved on from the stage before.",
    "why": "Width is a length, so bars compare as accurately as a bar chart, and the centred stack reads as a process at a glance. Printing each step's conversion names the leak instead of leaving it to the eye.",
    "watch": "Counts must be from one cohort moving through ordered stages; mixing periods makes conversion meaningless. A stage larger than the one before it isn't a funnel. Width is linear in the count, never area.",
}


def render(ctx) -> None:
    if not isinstance(ctx.data, list) or len(ctx.data) < 2:
        raise SpecError("funnel: needs at least two stage rows in `data`")
    stages = [str(s) for s in ctx.values("x", cast=str)]
    counts = ctx.values("y")
    if len(set(stages)) != len(stages):
        raise SpecError("funnel: stage names in encoding.x must be unique")
    for s, v in zip(stages, counts):
        if v is None or v < 0:
            raise SpecError(f"funnel: stage {s!r} has count {v!r}; counts must be numbers >= 0")
    for i in range(1, len(counts)):
        if counts[i] > counts[i - 1]:
            raise SpecError(f"funnel: stage {stages[i]!r} ({counts[i]:g}) is larger than {stages[i - 1]!r} "
                            f"({counts[i - 1]:g}). Funnel stages can only shrink; list stages in process order, "
                            "or use a bar chart if they are not one cohort")
    if counts[0] <= 0:
        raise SpecError("funnel: the first stage count must be > 0")
    for f in ctx.focus:
        if f not in stages:
            raise SpecError(f"funnel: focus {f!r} is not a stage (have: {', '.join(stages)})")
    ctx.svg_attrs["baseline-zero"] = "true"

    conv = [None] + [counts[i] / counts[i - 1] if counts[i - 1] else 0.0 for i in range(1, len(counts))]
    conv_txt = [""] + [fmtlib.format_number(c, {"kind": "pct", "precision": 1 if c < 0.1 else 0}) for c in conv[1:]]
    val_txt = [ctx.fmt(v) for v in counts]
    label_w = ctx.label_width(stages)
    val_w = max(max(textlib.width(t, FONT_VALUE + 1, "mono") for t in val_txt), textlib.width("COUNT", 10, "mono"))
    conv_w = max(max(textlib.width(t, FONT_VALUE + 1, "mono") for t in conv_txt), textlib.width("FROM PREVIOUS", 10, "mono"))
    right = 24 + val_w + 28 + conv_w
    plot = ctx.plot_rect(left=24 + label_w + 20, right=right + 20, top=40, bottom=32)
    band = Band(stages, [plot.y, plot.y1], padding_inner=0.32, padding_outer=0.05)
    cx = plot.cx
    px_per = plot.w / counts[0]
    x_val = ctx.W - 24 - conv_w - 28
    x_conv = ctx.W - 24

    axes.axis_title(ctx, "Count", x_val, plot.y - 18, anchor="end")
    axes.axis_title(ctx, "From previous", x_conv, plot.y - 18, anchor="end")
    ctx.add(svg.el("line", x1=float(cx), x2=float(cx), y1=float(plot.y - 6), y2=float(plot.y1),
                   stroke=ctx.c("rule"), stroke_width=1, class_="axis"))
    prev = None
    for i, (s, v) in enumerate(zip(stages, counts)):
        y0 = band(s)
        w = v * px_per
        focal = ctx.is_focus(s)
        fill = ctx.mark(s)
        if prev is not None:  # connector: the lost share, as a faint trapezoid between bars
            pw, py1 = prev
            ctx.add(svg.el("path", d=svg.path_d([(cx - pw / 2, py1), (cx + pw / 2, py1), (cx + w / 2, y0),
                                                 (cx - w / 2, y0)], close=True),
                           fill=ctx.alpha("muted", 0.10), class_="connector"))
        tip = f"{s}: {v:,.10g}" + (f" ({conv[i] * 100:.1f}% of {stages[i - 1]})" if i else "")
        ctx.add(svg.el("rect", svg.title(tip), x=float(cx - w / 2), y=float(y0), width=float(w),
                       height=float(band.bandwidth), fill=fill, **ctx.len_attrs(v, "count", "x")))
        cy = y0 + band.bandwidth / 2
        ctx.add(ctx.label(plot.x - 20, cy + 4, s, role="accent" if focal else "ink", anchor="end"))
        ctx.add(ctx.mono(x_val, cy + 4.5, val_txt[i], size=FONT_VALUE + 1, role="accent" if focal else "ink",
                         anchor="end", weight=500))
        if i:
            ctx.add(ctx.mono(x_conv, cy + 4.5, conv_txt[i], size=FONT_VALUE + 1,
                             role="accent" if focal else "muted", anchor="end", weight=500))
        ctx.anchor(s, cx + max(w / 2, 4) + 6, cy)
        ctx.anchor(f"{s}:left", cx - max(w / 2, 4) - 6, cy)
        prev = (w, y0 + band.bandwidth)
    overall = counts[-1] / counts[0]
    ctx.add(ctx.mono(x_conv, plot.y1 + 22, f"End to end: {fmtlib.format_number(overall, {'kind': 'pct', 'precision': 1})}"
                     f" ({stages[0]} → {stages[-1]})", size=10, role="soft", anchor="end"))
