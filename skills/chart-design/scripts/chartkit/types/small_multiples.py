"""Small multiples: one panel per series, every panel on the same x and y scales."""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_TICK, FONT_VALUE, Rect, SpecError
from ..scales import Linear, Time
from . import _evo_common as evo

META = {
    "slug": "small-multiples",
    "name": "Small multiples",
    "family": "evolution",
    "encoding": "position on repeated aligned scales",
    "best_for": "Comparing the trend of six or more series without a tangle of lines",
    "read": "Each panel is one series over the same period, drawn on the same vertical scale, so a higher line is a bigger value in every panel. Faint grey lines are the other series, for context.",
    "why": "Tufte's small multiples: one design repeated, so the eye learns it once and then compares. Shared scales make panels comparable; giving each series its own panel removes the overlap that wrecks a multi-line chart past five lines.",
    "watch": "The shared scale is the point: per-panel scales would make every series look equally volatile. If one series dwarfs the rest, the small ones flatten; index them (start = 100) or chart rates instead.",
}


def _grid(n: int, W: float, H: float, cols_opt) -> tuple[int, int]:
    if cols_opt:
        cols = int(cols_opt)
        if cols < 1:
            raise SpecError("small-multiples: options.columns must be >= 1")
    else:
        cols = max(1, math.ceil(math.sqrt(n * (W / H) / 1.2)))
    rows = math.ceil(n / cols)
    if not cols_opt:
        cols = math.ceil(n / rows)
    return cols, rows


def render(ctx) -> None:
    dates, keys, table = evo.long_series(ctx)
    for f in ctx.focus:
        if f not in keys:
            raise SpecError(f"small-multiples: focus {f!r} is not a series (have: {', '.join(keys)})")
    if len(keys) < 2:
        raise SpecError("small-multiples: one series only; use `line`")
    present = [v for k in keys for v in table[k].values() if v is not None]
    if not present:
        raise SpecError("small-multiples: every value is null")
    zero = ctx.opt.get("zero", True)
    context = ctx.opt.get("context", True)
    n = len(keys)

    outer = ctx.plot_rect(left=24, right=24, top=34, bottom=28)
    y_probe = Linear([min(present), max(present)], [1, 0], zero=zero, count=4)
    f = ctx.tick_fmt(y_probe.step)
    tick_w = max(textlib.width(f(t), FONT_TICK, "mono") for t in y_probe.ticks())
    left = outer.x + tick_w + 10
    cols, rows = _grid(n, outer.w, outer.h, ctx.opt.get("columns"))
    hgap, head, vgap = 22.0, 22.0, 30.0
    pw = (outer.x1 - left - hgap * (cols - 1)) / cols
    ph = (outer.h - rows * head - vgap * (rows - 1)) / rows
    if pw < 90 or ph < 50:
        raise SpecError(f"small-multiples: {n} panels leave {pw:.0f}×{ph:.0f}px each; set options.columns "
                        "or use a larger `size` (doc-tall, doc-wide)")
    ctx.svg_attrs["baseline-zero"] = "true" if y_probe.includes_zero else "false"
    ctx.add(ctx.mono(outer.x1, 14, "same y scale in every panel", size=10, role="soft", anchor="end"))
    if not y_probe.includes_zero:
        ctx.add(ctx.mono(outer.x, 14, "axis floor ≠ 0", size=10, role="soft"))

    for i, k in enumerate(keys):
        r, c = divmod(i, cols)
        px = left + c * (pw + hgap)
        py = outer.y + r * (ph + head + vgap) + head
        p = Rect(px, py, pw, ph)
        y = Linear([min(present), max(present)], [p.y1, p.y], zero=zero, count=4)
        x = Time(dates, [p.x, p.x1], count=3)
        _panel_axes(ctx, p, x, y, f, first_col=(c == 0), bottom=(i + cols >= n))
        if context:
            for o in keys:
                if o == k:
                    continue
                for run in evo.runs([(x(d), None if table[o][d] is None else y(table[o][d])) for d in dates]):
                    if len(run) > 1:
                        ctx.add(svg.el("path", d=svg.path_d(run), fill="none", stroke=ctx.alpha("muted", 0.2),
                                       stroke_width=1, stroke_linejoin="round", class_="context"))
        focal = ctx.is_focus(k)
        col = ctx.c("accent") if focal else ctx.c("muted")
        for run in evo.runs([(x(d), None if table[k][d] is None else y(table[k][d])) for d in dates]):
            if len(run) == 1:
                ctx.add(svg.el("circle", cx=float(run[0][0]), cy=float(run[0][1]), r=2, fill=col))
            else:
                ctx.add(svg.el("path", d=svg.path_d(run), fill="none", stroke=col, stroke_width=2.5 if focal else 2,
                               stroke_linejoin="round", stroke_linecap="round", class_="series"))
        for d in dates:
            v = table[k][d]
            if v is None:
                continue
            ctx.add(svg.el("circle", svg.title(f"{k} · {d}: {ctx.fmt(v)} ({v:,.10g})"), cx=float(x(d)),
                           cy=float(y(v)), r=3.5, fill=col, fill_opacity=0, data_v=f"{v:g}"))
            ctx.anchor(f"{k}:{d}", x(d), y(v))
        last_d = next((d for d in reversed(dates) if table[k][d] is not None), None)
        if last_d is None:
            raise SpecError(f"small-multiples: series {k!r} has no values")
        lv = table[k][last_d]
        ctx.add(svg.el("circle", cx=float(x(last_d)), cy=float(y(lv)), r=3, fill=col))
        ctx.anchor(k, x(last_d), y(lv))
        name = textlib.truncate(k, pw - evo.value_width(ctx, ctx.fmt(lv)) - 10, FONT_LABEL, "sans")
        ctx.add(ctx.label(p.x, p.y - 9, name, size=FONT_LABEL, role="accent" if focal else "ink"))
        ctx.add(ctx.mono(p.x1, p.y - 9, ctx.fmt(lv), size=FONT_VALUE, role="accent" if focal else "muted",
                         anchor="end", weight=500))


def _panel_axes(ctx, p: Rect, x: Time, y: Linear, f, first_col: bool, bottom: bool) -> None:
    out = []
    for t in y.ticks():
        yy = y(t)
        zero = abs(t) < 1e-12
        out.append(svg.el("line", x1=float(p.x), x2=float(p.x1), y1=float(yy), y2=float(yy),
                          stroke=ctx.c("rule-solid") if zero else ctx.c("rule"), stroke_width=1))
        if first_col:
            out.append(ctx.mono(p.x - 8, yy + 4, f(t), anchor="end"))
    ticks = x.ticks()
    for j, (d, lab) in enumerate(ticks):
        xx = x(d)
        out.append(svg.el("line", x1=float(xx), x2=float(xx), y1=float(p.y1), y2=float(p.y1 + 3),
                          stroke=ctx.c("rule-solid"), stroke_width=1))
        if bottom:
            w = textlib.width(lab, FONT_TICK, "mono")
            anchor = "start" if xx - w / 2 < p.x - 4 else ("end" if xx + w / 2 > p.x1 + 4 else "middle")
            out.append(ctx.mono(xx, p.y1 + 16, lab, anchor=anchor))
    ctx.add(svg.g(out, class_="axis panel-axis"))
