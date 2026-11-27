"""Stacked bands over time: stacked area (zero), percent stacked area (expand), streamgraph (wiggle).

Shared by stacked_area.py, percent_stacked_area.py and streamgraph.py. Underscore module: not a type.
"""
from __future__ import annotations

from .. import axes, svg
from .. import color as colorlib
from .. import fmt as fmtlib
from .. import text as textlib
from ..ctx import FONT_LABEL, SpecError
from ..scales import Linear, tick_step
from . import _evo_common as evo


def _order(ctx, keys: list[str], table: dict, dates: list[str], mode: str) -> list[str]:
    slug = ctx.meta["slug"]
    want = ctx.opt.get("order")
    if want is not None:
        if not isinstance(want, list) or sorted(map(str, want)) != sorted(keys):
            raise SpecError(f"{slug}: options.order must list every series exactly once (have: {', '.join(keys)})")
        return [str(k) for k in want]
    if mode == "wiggle":
        # inside-out (Byron & Wattenberg): earliest-peaking series in the middle, later ones outward
        peak = {k: max(range(len(dates)), key=lambda j: table[k][dates[j]]) for k in keys}
        tops, bots, st, sb = [], [], 0.0, 0.0
        for k in sorted(keys, key=lambda k: peak[k]):
            total = sum(table[k].values())
            if st < sb:
                tops.append(k)
                st += total
            else:
                bots.append(k)
                sb += total
        return list(reversed(bots)) + tops
    # bottom band sits on the common baseline: the focal series goes there
    return [k for k in keys if ctx.is_focus(k)] + [k for k in keys if not ctx.is_focus(k)]


def _offsets(order, table, dates, mode) -> list[float]:
    """Baseline (value units) under the first band at each date."""
    m = len(dates)
    if mode in ("zero", "expand"):
        return [0.0] * m
    if mode == "silhouette":
        return [-sum(table[k][d] for k in order) / 2 for d in dates]
    y0 = [0.0] * m
    for j in range(1, m):
        s1 = s2 = 0.0
        for i, k in enumerate(order):
            a, b = table[k][dates[j]], table[k][dates[j - 1]]
            s3 = (a - b) / 2 + sum(table[order[q]][dates[j]] - table[order[q]][dates[j - 1]] for q in range(i))
            s1 += a
            s2 += s3 * a
        y0[j] = y0[j - 1] - (s2 / s1 if s1 else 0.0)
    return y0


def _colors(ctx, order: list[str], mode: str) -> dict:
    """(fill, edge, text) per band."""
    out = {}
    base = evo.palette_or_muted(ctx, order)
    strong = mode == "wiggle"
    for i, k in enumerate(order):
        if ctx.focus and not ctx.is_focus(k):
            fill = ctx.alpha("muted", (0.30, 0.18)[i % 2] if strong else (0.20, 0.10)[i % 2])
            edge = ctx.c("muted")
        else:
            fill = (ctx.alpha("accent", 0.75 if strong else 0.35) if ctx.is_focus(k)
                    else colorlib.with_alpha(base[k], 0.75 if strong else 0.30))
            edge = base[k]
        out[k] = (fill, edge)
    return out


def render_stack(ctx, mode: str) -> None:
    slug = ctx.meta["slug"]
    dates, keys, table = evo.long_series(ctx)
    if len(keys) < 2:
        raise SpecError(f"{slug}: only one series in encoding.series; use `area` for a single series")
    for k in keys:
        for d in dates:
            v = table[k][d]
            if v is None:
                raise SpecError(f"{slug}: series {k!r} has no value for {d}. A stack needs every series at every "
                                "date; give 0 if it truly was zero, or use multi-line, which breaks lines at gaps")
            if v < 0:
                raise SpecError(f"{slug}: series {k!r} is negative at {d}; stacked bands need values >= 0")
    order = _order(ctx, keys, table, dates, mode)
    totals = [sum(table[k][d] for k in order) for d in dates]
    if mode == "expand" and any(t <= 0 for t in totals):
        raise SpecError(f"{slug}: a date where every series is 0 has no share to show")
    colors = _colors(ctx, order, mode)
    pct = mode == "expand"

    def val(k, j):
        v = table[k][dates[j]]
        return v / totals[j] if pct else v

    last = len(dates) - 1
    if pct:
        end_texts = {k: fmtlib.format_number(val(k, last), {"kind": "pct"}) for k in order}
    else:
        end_texts = {k: ctx.fmt(table[k][dates[last]]) for k in order}
    lab_w = max(evo.label_width(ctx, k) + 6 + evo.value_width(ctx, end_texts[k]) for k in order)
    if mode == "zero":
        lab_w = max(lab_w, evo.label_width(ctx, "Total") + 6 + evo.value_width(ctx, ctx.fmt(totals[last])))

    offs = _offsets(order, table, dates, mode)
    # cumulative bottoms/tops in value units
    bottoms, tops = {}, {}
    run = list(offs)
    for k in order:
        bottoms[k] = list(run)
        run = [run[j] + val(k, j) for j in range(len(dates))]
        tops[k] = list(run)

    if mode == "wiggle":
        lo, hi = min(offs), max(run)
        plot = ctx.plot_rect(left=48, right=24 + 10 + lab_w, top=50, bottom=32)
        pad = plot.h * 0.04
        y = Linear([lo, hi], [plot.y1 - pad, plot.y + pad], nice_ticks=False)
        ctx.svg_attrs["baseline-zero"] = "false"
    else:
        plot = ctx.plot_rect(left=64, right=24 + 10 + lab_w, top=28, bottom=32)
        y = Linear([0, 1 if pct else max(totals)], [plot.y1, plot.y], zero=True)
        f = (lambda v: fmtlib.format_number(v, {"kind": "pct"})) if pct else ctx.tick_fmt(y.step)
        tw = max(textlib.width(f(t), 11, "mono") for t in y.ticks())
        plot.x = 24 + tw + 12
        plot.w = ctx.W - plot.x - (24 + 10 + lab_w)
        ctx.svg_attrs["baseline-zero"] = "true"
        evo.y_axis(ctx, y, plot, f)
        evo.y_title(ctx, plot, ctx.opt.get("value_title"))
    x = evo.make_time(dates, plot)
    axes.x_time(ctx, x, plot)
    xs = [x(d) for d in dates]

    for k in order:
        fill, edge = colors[k]
        top_pts = [(xs[j], y(tops[k][j])) for j in range(len(dates))]
        bot_pts = [(xs[j], y(bottoms[k][j])) for j in range(len(dates))]
        ctx.add(svg.el("path", svg.title(k), d=svg.path_d(top_pts + bot_pts[::-1], close=True),
                       fill=fill, stroke=ctx.c("paper") if mode == "wiggle" else "none",
                       stroke_width=1 if mode == "wiggle" else None, class_="band"))
        if mode != "wiggle":
            ctx.add(svg.el("path", d=svg.path_d(top_pts), fill="none", stroke=edge,
                           stroke_width=2 if ctx.is_focus(k) else 1.25, stroke_linejoin="round"))
    if mode == "zero":
        axes.baseline(ctx, plot, y=y(0))

    # tooltips + anchors at band middles
    for k in order:
        for j, d in enumerate(dates):
            mid = (y(tops[k][j]) + y(bottoms[k][j])) / 2
            raw = table[k][d]
            tip = f"{k} · {d}: {raw:,.10g} ({raw / totals[j] * 100:.1f}% of {totals[j]:,.10g})"
            ctx.add(svg.el("circle", svg.title(tip), cx=float(xs[j]), cy=float(mid), r=4,
                           fill=colors[k][1], fill_opacity=0, data_v=f"{raw:g}"))
            ctx.anchor(f"{k}:{d}", xs[j], y(tops[k][j]))  # the band's top edge at that date
    for j, d in enumerate(dates):
        ctx.anchor(d, xs[j], y(run[j]))

    _labels(ctx, mode, order, dates, xs, y, tops, bottoms, colors, end_texts, totals, plot)
    if mode == "wiggle":
        _scale_key(ctx, plot, y)


def _labels(ctx, mode, order, dates, xs, y, tops, bottoms, colors, end_texts, totals, plot) -> None:
    last = len(dates) - 1
    lx = plot.x1 + 10
    outside = []
    for k in order:
        th = [y(bottoms[k][j]) - y(tops[k][j]) for j in range(len(dates))]
        if mode == "wiggle":
            # inside the band at its thickest interior point, when the name fits there
            w = evo.label_width(ctx, k)
            cands = [j for j in range(len(dates)) if xs[j] - w / 2 > plot.x + 4 and xs[j] + w / 2 < plot.x1 - 4]
            j = max(cands, key=lambda q: th[q], default=None)
            if j is not None and th[j] >= FONT_LABEL + 8:
                mid = (y(tops[k][j]) + y(bottoms[k][j])) / 2
                fill = colors[k][0]
                ctx.add_overlay(ctx.label(xs[j], mid + 4, k, role=ctx.text_on(fill), anchor="middle"))
                ctx.anchor(k, xs[j], mid)
                continue
        mid = (y(tops[k][last]) + y(bottoms[k][last])) / 2
        outside.append((k, mid))
        ctx.anchor(k, xs[last], mid)
    items = [(k, m + 4, end_texts.get(k, "")) for k, m in outside]
    if mode == "zero":
        items.append(("Total", y(tops[order[-1]][last]) + 4, ctx.fmt(totals[last])))
    if not items:
        return
    got = evo.spread([w for _, w, _ in items], FONT_LABEL + 3, plot.y + 8, plot.y1 + 4)
    for (k, want, txt), g in zip(items, got):
        color = ctx.c("ink") if k == "Total" and k not in colors else colors[k][1]
        if abs(g - want) > 2:
            ctx.add(svg.el("line", x1=float(plot.x1 + 2), y1=float(want - 4), x2=float(lx - 3), y2=float(g - 4),
                           stroke=ctx.c("rule-solid"), stroke_width=1))
        ctx.add_overlay(evo.name_value(ctx, lx, g, k, txt, color))


def _scale_key(ctx, plot, y) -> None:
    """Streamgraphs have no value axis: a thickness key says how much a given band height holds."""
    unit = abs(y(1) - y(0))  # px per value unit
    v = tick_step(0, 26 / unit, 1) if unit > 0 else 1.0
    while v * unit > 30:
        v /= 2
    h = v * unit
    x0, y0 = plot.x + 2, 10.0
    ctx.add(svg.el("rect", x=float(x0), y=y0, width=8, height=float(h), fill=ctx.c("muted"), class_="key"))
    ctx.add(ctx.mono(x0 + 14, y0 + h / 2 + 4, f"band thickness {ctx.fmt(v)}", size=10, role="soft"))
