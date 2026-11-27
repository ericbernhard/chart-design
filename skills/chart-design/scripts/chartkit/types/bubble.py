"""Bubble chart: a scatter whose third variable is circle AREA (radius ∝ √value)."""
from __future__ import annotations

from .. import svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, FONT_TICK, SpecError
from ..scales import Sqrt, nice
from . import _dist_common as dc

META = {
    "slug": "bubble",
    "name": "Bubble chart",
    "family": "correlation",
    "encoding": "position × position + area",
    "best_for": "Two numeric variables plus a coarse sense of size (revenue, population) for a dozen or two items",
    "read": "Each circle is one item placed by its two values; the circle's area, not its width, is the third "
            "value. Compare sizes with the key: a circle twice the area is twice the value.",
    "why": "It adds a magnitude to a scatter without a second chart, so 'big and slow' versus 'small and fast' "
           "reads in one view.",
    "watch": "People underestimate area, so bubble size is a coarse signal only; put exact values in labels or "
             "tooltips. Radius must scale with √value; past ~30 bubbles they occlude each other.",
    "size": "doc-wide",
}


def render(ctx) -> None:
    dc.require_rows(ctx, 2)
    xs, ys, ss = dc.nums(ctx, "x"), dc.nums(ctx, "y"), dc.nums(ctx, "size")
    if any(v < 0 for v in ss):
        raise SpecError("bubble: `encoding.size` values must be ≥ 0 (area cannot encode a negative); "
                        "use color or a diverging scatter for signed values")
    if len(xs) > 60:
        raise SpecError(f"bubble: {len(xs)} bubbles occlude each other; keep ≤60 or use type \"scatter\"")
    labels = dc.strs(ctx, "label") if ctx.enc.get("label") else [None] * len(xs)
    dc.check_focus(ctx, [l for l in labels if l], "bubble label")
    key_w = 150
    plot, x, y = dc.xy_frame(ctx, xs, ys, right=32 + key_w, pad=0.09, x_title=ctx.opt.get("x_title"),
                             y_title_s=ctx.opt.get("y_title"))
    dc.coord_anchors(ctx, x, y)
    rmax = dc.opt_num(ctx, "max_radius", min(42.0, plot.h / 9), lo=4, hi=120)
    smax = max(ss) or 1.0
    rs = Sqrt(smax, rmax)
    placer = dc.Placer(plot)
    rows = sorted(zip(xs, ys, ss, labels), key=lambda t: -t[2])  # largest first, small ones stay visible
    fkey = "size_format"
    for a, b, s, lab in rows:
        px, py, r = x(a), y(b), rs(s)
        placer.block_point(px, py, max(r, 3) * 0.9)
        focal = ctx.is_focus(lab)
        role = "accent" if focal else "muted"
        tip = f"{lab + ': ' if lab else ''}{dc.fmt(ctx, a, 'x')}, {dc.fmt(ctx, b, 'y')}, {ctx.fmt(s, fkey)}"
        ctx.add(svg.el("circle", svg.title(tip), cx=float(px), cy=float(py), r=float(r),
                       fill=ctx.alpha(role, 0.55 if focal else 0.28), stroke=ctx.c(role), stroke_width=1.25,
                       **ctx.area_attrs(s, "size")))
        if lab:
            ctx.anchor(lab, px, py)
    # labels: focal first, then every other bubble where a label fits without touching anything
    for want_focal in (True, False):
        for a, b, s, lab in sorted(rows, key=lambda t: -t[2]):
            if not lab or ctx.is_focus(lab) != want_focal:
                continue
            got = placer.place(x(a), y(b), lab, size=FONT_LABEL if want_focal else FONT_LABEL - 1,
                               weight=600 if want_focal else 500, r=rs(s), force=want_focal)
            if got:
                anchor, tx, ty = got
                ctx.add_overlay(ctx.label(tx, ty, lab, size=FONT_LABEL if want_focal else FONT_LABEL - 1,
                                          role="accent" if want_focal else "ink", anchor=anchor,
                                          weight=600 if want_focal else 500))
    _size_key(ctx, plot, rs, smax, key_w)


def _size_key(ctx, plot, rs, smax, key_w) -> None:
    """Nested reference circles at nice values, bottom-aligned, in the right margin (area-tagged too)."""
    _, top, step = nice(0, smax, 4)
    # reference values on the half-step grid only, so the printed key value is exact (never 7.5 shown as "8")
    half = step / 2
    vals = []
    for v in (top, top / 2, top / 4, top / 5, top / 10):
        on_grid = abs(v / half - round(v / half)) < 1e-9
        if on_grid and v <= smax * 1.25 and rs(v) >= 3 and len(vals) < 3 and (not vals or rs(vals[-1]) - rs(v) >= 7):
            vals.append(v)
    if not vals:
        return
    cx = plot.x1 + 24 + rs(vals[0])
    base = plot.y + 24 + 2 * rs(vals[0])
    title = ctx.opt.get("size_title") or ctx.field("size")
    out = [ctx.label(plot.x1 + 24, plot.y + 4, textlib.truncate(str(title).upper(), key_w - 8, FONT_AXIS_TITLE,
                                                               "mono"),
                     size=FONT_AXIS_TITLE, role="soft", weight=500, family="mono", letter_spacing="0.12em")]
    for v in vals:
        r = rs(v)
        out.append(svg.el("circle", svg.title(f"Key: {ctx.fmt(v, 'size_format')}"), cx=float(cx), cy=float(base - r),
                          r=float(r), fill="none", stroke=ctx.c("soft"), stroke_width=1,
                          **ctx.area_attrs(v, "size")))
        out.append(svg.el("line", x1=float(cx), x2=float(cx + rs(vals[0]) + 8), y1=float(base - 2 * r),
                          y2=float(base - 2 * r), stroke=ctx.c("rule-solid"), stroke_width=0.75,
                          stroke_dasharray="2,2"))
        out.append(ctx.mono(cx + rs(vals[0]) + 11, base - 2 * r + 4, ctx.fmt(v, "size_format"),
                            size=FONT_TICK - 1, role="muted"))
    ctx.add(svg.g(out, class_="key"))
