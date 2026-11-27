"""Keys shared by the map and matrix types: a stepped color-ramp key and a nested circle-size key.

Gradients are banned (self_check), so ramps are shown as classed steps.
"""
from __future__ import annotations

import math

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_TICK, SpecError
from ..scales import Linear


class Classes:
    """Classed color scale: nice breaks over [lo, hi] (or explicit `breaks`), one ramp color per class."""

    def __init__(self, ctx, values: list[float], n: int = 5, breaks=None, midpoint=None, slug: str = ""):
        lo, hi = min(values), max(values)
        self.midpoint = midpoint
        if breaks:
            try:
                b = sorted(float(v) for v in breaks)
            except (TypeError, ValueError) as exc:
                raise SpecError(f"{slug}: options.breaks must be a list of numbers") from exc
            if len(b) < 3:
                raise SpecError(f"{slug}: options.breaks needs at least 3 numbers (two classes)")
            if b[0] > lo or b[-1] < hi:
                raise SpecError(f"{slug}: options.breaks {b[0]:g}–{b[-1]:g} must span the data range {lo:g}–{hi:g}")
        else:
            scale = Linear([lo, hi], [0, 1], count=max(2, int(n)))
            b = scale.ticks()
            if b[0] > lo:
                b.insert(0, scale.d0)
            if b[-1] < hi:
                b.append(scale.d1)
        self.breaks = b
        self.step = (b[-1] - b[0]) / max(1, len(b) - 1)
        k = len(b) - 1
        if midpoint is None:
            # 0.12 floor keeps the lowest class off the paper color in both skins
            self.colors = [ctx.seq(0.12 + 0.88 * (i / max(1, k - 1))) for i in range(k)]
        else:
            m = float(midpoint)
            span = max(abs(b[0] - m), abs(b[-1] - m)) or 1.0
            self.colors = [ctx.div(((b[i] + b[i + 1]) / 2 - m) / span) for i in range(k)]

    def __call__(self, v: float) -> str:
        b = self.breaks
        for i in range(len(b) - 1):
            if v <= b[i + 1] or i == len(b) - 2:
                return self.colors[i]
        return self.colors[-1]


def ramp_key(ctx, x: float, y: float, classes: Classes, title: str, fmt, swatch_w: float = 44,
             swatch_h: float = 10, no_data_fill: str | None = None) -> tuple[float, float]:
    """Stepped key: title above, swatches in a row, break labels under the joints.
    Returns (width, height) drawn. `no_data_fill` adds a separate "no data" swatch."""
    out = [ctx.label(x, y, title.upper(), size=FONT_AXIS_TITLE, role="soft", weight=500, family="mono",
                     letter_spacing="0.12em", class_="key-title")]
    sy = y + 8
    for i, col in enumerate(classes.colors):
        out.append(svg.el("rect", x=float(x + i * swatch_w), y=float(sy), width=float(swatch_w), height=float(swatch_h),
                          fill=col, stroke=ctx.c("paper"), stroke_width=1))
    labels = [fmt(b) for b in classes.breaks]
    for i, lab in enumerate(labels):
        out.append(ctx.mono(x + i * swatch_w, sy + swatch_h + 13, lab, size=FONT_TICK - 1, anchor="middle"))
    w = len(classes.colors) * swatch_w + textlib.width(labels[-1], FONT_TICK - 1, "mono") / 2
    if no_data_fill:
        nx = x + w + 18
        out.append(svg.el("rect", x=float(nx), y=float(sy), width=float(swatch_h * 1.6), height=float(swatch_h),
                          fill=no_data_fill, stroke=ctx.c("rule-solid"), stroke_width=0.75))
        out.append(ctx.mono(nx + swatch_h * 1.6 + 6, sy + swatch_h - 1, "no data", size=FONT_TICK - 1))
        w = nx + swatch_h * 1.6 + 6 + textlib.width("no data", FONT_TICK - 1, "mono") - x
    ctx.add(svg.g(out, class_="key"))
    return w, swatch_h + 8 + 16


def key_width(classes: Classes, fmt, swatch_w: float = 44, no_data: bool = False, swatch_h: float = 10) -> float:
    w = len(classes.colors) * swatch_w + textlib.width(fmt(classes.breaks[-1]), FONT_TICK - 1, "mono") / 2
    if no_data:
        w += 18 + swatch_h * 1.6 + 6 + textlib.width("no data", FONT_TICK - 1, "mono")
    return w


def size_key_values(vmax: float, cap: float = 1.0) -> list[float]:
    """Two or three round reference values at or under cap·max (e.g. 500, 200, 50)."""
    vmax = vmax * cap
    if vmax <= 0:
        return []
    p = 10 ** math.floor(math.log10(vmax))
    top = max(m * p for m in (1, 2, 5, 10) if m * p <= vmax)
    vals = [top]
    for f in (0.4, 0.1):
        v = top * f
        q = 10 ** math.floor(math.log10(v)) if v > 0 else 1
        v = round(v / q) * q
        if 0 < v < vals[-1]:
            vals.append(v)
    return vals


def size_key(ctx, x: float, y_bottom: float, rscale, values: list[float], fmt, title: str) -> tuple[float, float]:
    """Nested circles sharing a bottom tangent, value labels to the right with leaders.
    The key circles use the chart's own Sqrt scale, so they read on the same area scale."""
    if not values:
        return 0.0, 0.0
    rmax = rscale(values[0])
    cx = x + rmax
    out = []
    label_x = cx + rmax + 10
    prev_ty = None
    for v in values:
        r = rscale(v)
        cy = y_bottom - r
        out.append(svg.el("circle", cx=float(cx), cy=float(cy), r=float(r), fill="none",
                          stroke=ctx.c("rule-solid"), stroke_width=0.75))
        ty = cy - r
        if prev_ty is not None and ty - prev_ty < 12:
            ty = prev_ty + 12
        out.append(svg.el("line", x1=float(cx), x2=float(label_x - 3), y1=float(cy - r), y2=float(ty),
                          stroke=ctx.c("rule-solid"), stroke_width=0.75, stroke_dasharray="2,2"))
        out.append(ctx.mono(label_x, ty + 3.5, fmt(v), size=FONT_TICK - 1))
        prev_ty = ty
    title_y = y_bottom - 2 * rmax - 10
    out.append(ctx.label(x, title_y, title.upper(), size=FONT_AXIS_TITLE, role="soft", weight=500,
                         family="mono", letter_spacing="0.12em", class_="key-title"))
    w = max(label_x - x + max(textlib.width(fmt(v), FONT_TICK - 1, "mono") for v in values),
            textlib.width(title.upper(), FONT_AXIS_TITLE, "mono") + len(title) * 1.2)
    ctx.add(svg.g(out, class_="key"))
    return w, y_bottom - title_y + FONT_AXIS_TITLE
