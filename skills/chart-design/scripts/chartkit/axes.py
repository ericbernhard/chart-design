"""Axes, gridlines, baselines. Gridlines are `rule`; the zero line is `rule-solid`."""
from __future__ import annotations

from . import fmt as fmtlib
from . import svg
from .ctx import FONT_AXIS_TITLE, FONT_LABEL, FONT_TICK, Ctx, Rect
from .scales import Band, Linear, Time
from . import text as textlib


def y_linear(ctx: Ctx, scale: Linear, plot: Rect, title: str | None = None, grid: bool = True,
             fmt_key: str = "format", side: str = "left", fmt_spec=None) -> None:
    """`fmt_spec` lets a type force a tick format (e.g. "pct") regardless of the spec."""
    f = fmtlib.tick_formatter(fmt_spec, scale.step) if fmt_spec is not None else ctx.tick_fmt(scale.step, fmt_key)
    out = []
    for t in scale.ticks():
        y = scale(t)
        is_zero = abs(t) < 1e-12
        if grid or is_zero:
            out.append(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(y), y2=float(y),
                              stroke=ctx.c("rule-solid") if is_zero else ctx.c("rule"), stroke_width=1))
        tx = plot.x - 8 if side == "left" else plot.x1 + 8
        out.append(ctx.mono(tx, y + 4, f(t), anchor="end" if side == "left" else "start"))
    ctx.add(svg.g(out, class_="axis axis-y"))
    if title:
        # Titles sit above the plot, aligned to the SVG margin, so a title wider than the
        # tick labels can never run off the left (or right) edge.
        if side == "left":
            axis_title(ctx, title, 24, plot.y - 12, anchor="start")
        else:
            axis_title(ctx, title, ctx.W - 24, plot.y - 12, anchor="end")


def x_linear(ctx: Ctx, scale: Linear, plot: Rect, title: str | None = None, grid: bool = True,
             fmt_key: str = "format", fmt_spec=None) -> None:
    f = fmtlib.tick_formatter(fmt_spec, scale.step) if fmt_spec is not None else ctx.tick_fmt(scale.step, fmt_key)
    out = []
    for t in scale.ticks():
        x = scale(t)
        is_zero = abs(t) < 1e-12
        if grid or is_zero:
            out.append(svg.el("line", x1=float(x), x2=float(x), y1=float(plot.y), y2=float(plot.y1),
                              stroke=ctx.c("rule-solid") if is_zero else ctx.c("rule"), stroke_width=1))
        out.append(ctx.mono(x, plot.y1 + 18, f(t), anchor="middle"))
    ctx.add(svg.g(out, class_="axis axis-x"))
    if title:
        axis_title(ctx, title, plot.x1, plot.y1 + 36, anchor="end")


def x_time(ctx: Ctx, scale: Time, plot: Rect, grid: bool = False) -> None:
    out = [svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(plot.y1), y2=float(plot.y1),
                  stroke=ctx.c("rule-solid"), stroke_width=1)]
    for d, label in scale.ticks():
        x = scale(d)
        if grid:
            out.append(svg.el("line", x1=float(x), x2=float(x), y1=float(plot.y), y2=float(plot.y1),
                              stroke=ctx.c("rule"), stroke_width=1))
        out.append(svg.el("line", x1=float(x), x2=float(x), y1=float(plot.y1), y2=float(plot.y1 + 4),
                          stroke=ctx.c("rule-solid"), stroke_width=1))
        out.append(ctx.mono(x, plot.y1 + 18, label, anchor="middle"))
    ctx.add(svg.g(out, class_="axis axis-x"))


def x_band(ctx: Ctx, band: Band, plot: Rect, labels=None, size: int = FONT_LABEL) -> None:
    out = []
    for k in band.domain:
        lab = str(labels.get(k, k) if isinstance(labels, dict) else k)
        lab = textlib.truncate(lab, band.step - 4, size)
        out.append(ctx.label(band.center(k), plot.y1 + 20, lab, size=size,
                             role="accent" if ctx.is_focus(k) else "ink", anchor="middle"))
    ctx.add(svg.g(out, class_="axis axis-x"))


def y_band(ctx: Ctx, band: Band, plot: Rect, size: int = FONT_LABEL) -> None:
    out = []
    for k in band.domain:
        out.append(ctx.label(plot.x - 10, band.center(k) + size * 0.36, str(k), size=size,
                             role="accent" if ctx.is_focus(k) else "ink", anchor="end"))
    ctx.add(svg.g(out, class_="axis axis-y"))


def baseline(ctx: Ctx, plot: Rect, y: float | None = None, x: float | None = None) -> None:
    if y is not None:
        ctx.add(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(y), y2=float(y),
                       stroke=ctx.c("rule-solid"), stroke_width=1, class_="baseline"))
    if x is not None:
        ctx.add(svg.el("line", x1=float(x), x2=float(x), y1=float(plot.y), y2=float(plot.y1),
                       stroke=ctx.c("rule-solid"), stroke_width=1, class_="baseline"))


def axis_title(ctx: Ctx, s: str, x: float, y: float, anchor: str = "start") -> None:
    ctx.add(ctx.label(x, y, str(s).upper(), size=FONT_AXIS_TITLE, role="soft", anchor=anchor,
                      weight=500, family="mono", letter_spacing="0.12em"))


def tick_label_width(ctx: Ctx, scale: Linear, fmt_key: str = "format") -> float:
    f = ctx.tick_fmt(scale.step, fmt_key)
    return max(textlib.width(f(t), FONT_TICK, "mono") for t in scale.ticks())
