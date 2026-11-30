"""Sparklines: word-sized line charts set in a KPI table (Tufte's "datawords")."""
from __future__ import annotations

from .. import axes, svg
from .. import fmt as fmtlib
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Linear, Time
from . import _evo_common as evo

META = {
    "slug": "sparkline",
    "name": "Sparkline table",
    "family": "evolution",
    "encoding": "position (shape only)",
    "best_for": "A table of KPIs where each metric's recent trend matters but exact history does not",
    "read": "Each row is one metric: its name, a word-sized line of its recent history (oldest left, newest right, dot = latest), the latest value and the change over the period. Each sparkline has its own vertical scale.",
    "why": "Tufte's datawords: a trend in the space of a word puts shape next to the number it explains, so a table of KPIs shows direction and volatility without a chart per metric.",
    "watch": "Each line is scaled to its own min and max, so heights can't be compared across rows and small wiggles look large. The printed values carry the magnitude; for comparing trends on one scale use small multiples.",
}


def _row_format(ctx, metric: str):
    fmts = ctx.opt.get("formats", {})
    if not isinstance(fmts, dict):
        raise SpecError("sparkline: options.formats must map metric name -> format (e.g. {\"Churn\": \"pct\"})")
    return fmts.get(metric) or ctx.spec.get("format")


def _kind(spec) -> str:
    if spec is None:
        return "auto"
    return spec if isinstance(spec, str) else spec.get("kind", "auto")


def _change_text(ctx, metric: str, first: float, last: float) -> str:
    spec = _row_format(ctx, metric)
    mode = ctx.opt.get("change", "auto")
    if mode not in ("auto", "pct", "abs"):
        raise SpecError("sparkline: options.change must be \"auto\", \"pct\" or \"abs\"")
    d = last - first
    sign = "+" if d > 0 else ("−" if d < 0 else "±")
    if _kind(spec) == "pct" and mode != "pct":
        return f"{sign}{abs(d) * 100:.1f} pts"
    if mode == "abs":
        return sign + fmtlib.format_number(abs(d), spec).lstrip("−")
    if first == 0:
        return "n/a"
    return f"{sign}{abs(d / first) * 100:.1f}%"


def render(ctx) -> None:
    dates, keys, table = evo.long_series(ctx)
    for f in ctx.focus:
        if f not in keys:
            raise SpecError(f"sparkline: focus {f!r} is not a metric (have: {', '.join(keys)})")
    ctx.svg_attrs["baseline-zero"] = "false"
    n = len(keys)
    last_val, first_val, last_d = {}, {}, {}
    for k in keys:
        pres = [(d, table[k][d]) for d in dates if table[k][d] is not None]
        if len(pres) < 2:
            raise SpecError(f"sparkline: metric {k!r} needs at least two values")
        first_val[k], (last_d[k], last_val[k]) = pres[0][1], pres[-1]

    vtxt = {k: fmtlib.format_number(last_val[k], _row_format(ctx, k)) for k in keys}
    ctxt = {k: _change_text(ctx, k, first_val[k], last_val[k]) for k in keys}
    # options.good: metric -> "up" | "down" | "neutral". Named metrics color their change green when it
    # moves the good way and red when it doesn't, with an arrow so color is never the only signal.
    good = ctx.opt.get("good", {})
    if not isinstance(good, dict) or any(g not in ("up", "down", "neutral") for g in good.values()):
        raise SpecError('sparkline: options.good maps metric names to "up", "down" or "neutral"')
    unknown = [m for m in good if m not in keys]
    if unknown:
        raise SpecError(f"sparkline: options.good names {unknown[0]!r}, which is not a metric (have: {', '.join(keys)})")
    crole = {}
    for k in keys:
        d, g = last_val[k] - first_val[k], good.get(k)
        if g in ("up", "down") and d != 0:
            ctxt[k] = ("▲ " if d > 0 else "▼ ") + ctxt[k]
            crole[k] = "positive" if (d > 0) == (g == "up") else "negative"
    head_y = 34
    top = head_y + 14
    bottom = ctx.H - ctx.bottom_reserved() - 8
    row_h = min(76.0, (bottom - top) / n)
    name_w = max(textlib.width(k, FONT_LABEL + 1, "sans", 600) for k in keys)
    val_w = max(max(evo.value_width(ctx, v, FONT_LABEL + 1) for v in vtxt.values()),
                evo.value_width(ctx, "LATEST", 10))
    chg_w = max(max(evo.value_width(ctx, v) for v in ctxt.values()), evo.value_width(ctx, "CHANGE", 10))
    x_name = 24.0
    x_spark = x_name + name_w + 32
    room = ctx.W - 24.0 - x_spark - (24 + val_w + 32 + chg_w)
    spark_w = min(float(ctx.opt.get("spark_width", 480)), room)
    if spark_w < 80:
        raise SpecError("sparkline: metric names leave under 80px for the sparklines; shorten names or use doc-wide")
    x_val_r = x_spark + spark_w + 24 + val_w
    x_chg_r = x_val_r + 32 + chg_w
    x_end = x_chg_r
    spark_h = max(16.0, row_h * 0.5)
    xs = Time(dates, [x_spark, x_spark + spark_w])

    period = ctx.opt.get("period_label") or f"{dates[0]} to {dates[-1]}"
    axes.axis_title(ctx, "Metric", x_name, head_y)
    axes.axis_title(ctx, period, x_spark, head_y)
    axes.axis_title(ctx, "Latest", x_val_r, head_y, anchor="end")
    axes.axis_title(ctx, "Change", x_chg_r, head_y, anchor="end")
    ctx.add(svg.el("line", x1=24.0, x2=float(x_end), y1=float(head_y + 8), y2=float(head_y + 8),
                   stroke=ctx.c("rule-solid"), stroke_width=1))

    for i, k in enumerate(keys):
        y0 = top + i * row_h
        cy = y0 + row_h / 2
        focal = ctx.is_focus(k)
        role = "accent" if focal else "ink"
        if i < n - 1:
            ctx.add(svg.el("line", x1=24.0, x2=float(x_end), y1=float(y0 + row_h), y2=float(y0 + row_h),
                           stroke=ctx.c("rule"), stroke_width=1))
        ctx.add(ctx.label(x_name, cy + 4.5, k, size=FONT_LABEL + 1, role=role))
        vals = [v for v in table[k].values() if v is not None]
        ys = Linear([min(vals), max(vals)], [cy + spark_h / 2, cy - spark_h / 2], nice_ticks=False)
        if ys.d0 == ys.d1:
            ys = Linear([ys.d0 - 1, ys.d1 + 1], [cy + spark_h / 2, cy - spark_h / 2], nice_ticks=False)
        line_col = ctx.c("accent") if focal else ctx.c("muted")
        for run in evo.runs([(xs(d), None if table[k][d] is None else ys(table[k][d])) for d in dates]):
            if len(run) > 1:
                ctx.add(svg.el("path", d=svg.path_d(run), fill="none", stroke=line_col,
                               stroke_width=1.75 if focal else 1.25, stroke_linejoin="round",
                               stroke_linecap="round", class_="spark"))
        fmt_spec = _row_format(ctx, k)
        for d in dates:
            v = table[k][d]
            if v is None:
                continue
            ctx.add(svg.el("circle", svg.title(f"{k} · {d}: {fmtlib.format_number(v, fmt_spec)} ({v:,.10g})"),
                           cx=float(xs(d)), cy=float(ys(v)), r=3.5, fill=line_col, fill_opacity=0,
                           data_v=f"{v:g}"))
            ctx.anchor(f"{k}:{d}", xs(d), ys(v))
        lx, ly = xs(last_d[k]), ys(last_val[k])
        ctx.add(svg.el("circle", cx=float(lx), cy=float(ly), r=3, fill=ctx.c("accent") if focal else ctx.c("ink")))
        ctx.anchor(k, lx, ly)
        ctx.add(ctx.mono(x_val_r, cy + 4.5, vtxt[k], size=FONT_LABEL + 1, role=role, anchor="end", weight=500))
        ctx.add(ctx.mono(x_chg_r, cy + 4.5, ctxt[k], size=FONT_VALUE,
                         role=crole.get(k) or ("accent" if focal else "muted"), anchor="end",
                         weight=700 if k in crole else 500))
