"""Shared helpers for the distribution and correlation types.

Underscore module: the registry skips it. Validation, number-axis frames,
category/value frames, group colors, a collision-aware label placer, a
discrete ramp key, and coordinate anchors ("x,y" annotation targets).
"""
from __future__ import annotations

import math
import re

from .. import axes, svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_LABEL, FONT_TICK, Rect, SpecError
from ..scales import Band, Linear

_COORD_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$")


# ---------- validation ----------
def require_rows(ctx, n_min: int = 1) -> None:
    slug = ctx.meta["slug"]
    if not isinstance(ctx.data, list) or not ctx.data or not isinstance(ctx.data[0], dict):
        raise SpecError(f"{slug}: `data` must be a non-empty list of row objects")
    if len(ctx.data) < n_min:
        raise SpecError(f"{slug}: needs at least {n_min} rows in `data` (got {len(ctx.data)})")


def nums(ctx, channel: str) -> list[float]:
    """Numeric column for a channel; every row must have a finite number."""
    name = ctx.field(channel)
    vals = ctx.values(channel)
    for i, v in enumerate(vals):
        if v is None or not math.isfinite(v):
            raise SpecError(f"{ctx.meta['slug']}: row {i} has no numeric value for {name!r} "
                            f"(encoding.{channel}); fill it or drop the row")
    return vals


def strs(ctx, channel: str) -> list[str]:
    name = ctx.field(channel)
    out = []
    for i, row in enumerate(ctx.data):
        v = row.get(name)
        if v is None or str(v).strip() == "":
            raise SpecError(f"{ctx.meta['slug']}: row {i} has an empty {name!r} (encoding.{channel})")
        out.append(str(v))
    return out


def opt_num(ctx, key: str, default=None, lo=None, hi=None):
    v = ctx.opt.get(key, default)
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise SpecError(f"{ctx.meta['slug']}: `options.{key}` must be a number (got {v!r})")
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        rng = f"{lo if lo is not None else '-∞'}–{hi if hi is not None else '∞'}"
        raise SpecError(f"{ctx.meta['slug']}: `options.{key}` = {v!r} is outside {rng}")
    return float(v)


def opt_choice(ctx, key: str, choices: tuple, default):
    v = ctx.opt.get(key, default)
    if v not in choices:
        raise SpecError(f"{ctx.meta['slug']}: `options.{key}` = {v!r}; use one of {', '.join(map(repr, choices))}")
    return v


def check_keys(ctx, keys, valid, what: str, field: str = "focus") -> None:
    """Every key in `keys` must name something the chart draws; the error names the field and the options."""
    valid = {str(v) for v in valid}
    for f in keys:
        if str(f) not in valid:
            have = ", ".join(sorted(valid)[:10])
            raise SpecError(f"{ctx.meta['slug']}: `{field}` entry {f!r} matches no {what} (have: {have})")


def check_focus(ctx, valid, what: str) -> None:
    check_keys(ctx, ctx.focus, valid, what)


def grouped(ctx, gchan: str, vchan: str, min_n: int = 1) -> dict[str, list[float]]:
    """Values per group, in first-appearance order (or `options.order`)."""
    keys = strs(ctx, gchan)
    vals = nums(ctx, vchan)
    groups: dict[str, list[float]] = {}
    for k, v in zip(keys, vals):
        groups.setdefault(k, []).append(v)
    order = ctx.opt.get("order")
    if order is not None:
        if not isinstance(order, list):
            raise SpecError(f"{ctx.meta['slug']}: `options.order` must be a list of group names")
        missing = [str(o) for o in order if str(o) not in groups]
        if missing:
            raise SpecError(f"{ctx.meta['slug']}: `options.order` names {missing[0]!r}, which is not a group "
                            f"(have: {', '.join(groups)})")
        rest = [k for k in groups if k not in {str(o) for o in order}]
        groups = {k: groups[k] for k in [str(o) for o in order] + rest}
    for k, v in groups.items():
        if len(v) < min_n:
            raise SpecError(f"{ctx.meta['slug']}: group {k!r} has {len(v)} values; needs at least {min_n}")
    return groups


# ---------- formatting ----------
def fkey(ctx, axis: str) -> str:
    """Per-axis number format key (`x_format` / `y_format`), falling back to `format`."""
    k = f"{axis}_format"
    return k if (ctx.spec.get(k) or ctx.opt.get(k)) else "format"


def fmt(ctx, v, axis: str) -> str:
    return ctx.fmt(v, fkey(ctx, axis))


# ---------- colors ----------
def group_role(ctx, key, i: int, n: int, any_focus: bool) -> str:
    """Accent for the focal group; muted for the rest when one is focal; series palette for ≤6 otherwise."""
    if ctx.is_focus(key):
        return "accent"
    if any_focus or n > 6:
        return "muted"
    return f"series-{i % 6 + 1}"


# ---------- scales and frames ----------
def padded(vals, pad: float = 0.04, lo_clip=None) -> list[float]:
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or abs(hi) or 1.0
    lo, hi = lo - span * pad, hi + span * pad
    if lo_clip is not None and min(vals) >= lo_clip:
        lo = max(lo, lo_clip)
    return [lo, hi]


def y_title(ctx, s: str | None, plot: Rect) -> None:
    """Value-axis title above the tick column, left-aligned to the margin (never clipped)."""
    if s:
        axes.axis_title(ctx, s, 24, plot.y - 14, anchor="start")


def xy_frame(ctx, xs, ys, *, top=44, right=32, bottom=44, x_zero=False, y_zero=False,
             x_title=None, y_title_s=None, x_count=6, y_count=5, pad=0.04, legend=None,
             x_floor=None, y_floor=None, left_min=0.0):
    """Two linear axes: horizontal gridlines, a bottom baseline, tick labels, axis titles."""
    plot = ctx.plot_rect(left=64, right=right, top=top, bottom=bottom, legend=legend)
    # never pad a non-negative variable below zero (no "-5 days" ticks)
    x_floor = 0.0 if x_floor is None and min(xs) >= 0 else x_floor
    y_floor = 0.0 if y_floor is None and min(ys) >= 0 else y_floor
    y = Linear(padded(ys, pad, y_floor), [plot.y1, plot.y], zero=y_zero, count=y_count)
    plot.x = max(left_min, 24 + axes.tick_label_width(ctx, y, fkey(ctx, "y")) + 12)
    plot.w = ctx.W - plot.x - right
    x = Linear(padded(xs, pad, x_floor), [plot.x, plot.x1], zero=x_zero, count=x_count)
    axes.y_linear(ctx, y, plot, fmt_key=fkey(ctx, "y"))
    axes.x_linear(ctx, x, plot, grid=False, fmt_key=fkey(ctx, "x"))
    axes.baseline(ctx, plot, y=plot.y1)
    if x_title:
        axes.axis_title(ctx, x_title, plot.x1, plot.y1 + 36, anchor="end")
    y_title(ctx, y_title_s, plot)
    return plot, x, y


def coord_anchors(ctx, x, y) -> None:
    """Annotation targets written as "x,y" (data units) anchor at that point."""
    for note in ctx.spec.get("annotations", []) or []:
        t = str(note.get("target", ""))
        m = _COORD_RE.match(t)
        if m and t not in ctx.anchors:
            ctx.anchor(t, x(float(m[1])), y(float(m[2])))


class CatFrame:
    """Category axis × value axis, vertical or horizontal, for box / violin / strip."""

    def __init__(self, ctx, keys, values, *, horizontal: bool, value_title=None, counts=None,
                 padding_inner=0.3, top=44, zero=False):
        self.ctx, self.horizontal = ctx, horizontal
        fk = fkey(ctx, "y")
        if horizontal:
            left = 24 + ctx.label_width(keys) + 14
            right = 64 if counts else 32
            plot = ctx.plot_rect(left=left, right=right, top=top, bottom=44)
            v = Linear(padded(values, lo_clip=0.0), [plot.x, plot.x1], zero=zero)
            band = Band(keys, [plot.y, plot.y1], padding_inner=padding_inner, padding_outer=0.15)
            axes.x_linear(ctx, v, plot, grid=True, fmt_key=fk)
            axes.y_band(ctx, band, plot)
            if value_title:
                axes.axis_title(ctx, value_title, plot.x1, plot.y1 + 36, anchor="end")
            if counts:
                for k in keys:
                    ctx.add(ctx.mono(plot.x1 + 8, band.center(k) + 4, f"n={counts[k]}", size=10, role="soft"))
        else:
            plot = ctx.plot_rect(left=64, right=24, top=top, bottom=52 if counts else 36)
            v = Linear(padded(values, lo_clip=0.0), [plot.y1, plot.y], zero=zero)
            plot.x = 24 + axes.tick_label_width(ctx, v, fk) + 12
            plot.w = ctx.W - plot.x - 24
            band = Band(keys, [plot.x, plot.x1], padding_inner=padding_inner, padding_outer=0.15)
            axes.y_linear(ctx, v, plot, fmt_key=fk)
            axes.x_band(ctx, band, plot)
            axes.baseline(ctx, plot, y=plot.y1)
            y_title(ctx, value_title, plot)
            if counts:
                for k in keys:
                    ctx.add(ctx.mono(band.center(k), plot.y1 + 36, f"n={counts[k]}", size=10, role="soft",
                                     anchor="middle"))
        self.plot, self.v, self.band = plot, v, band

    def pt(self, c: float, val: float) -> tuple[float, float]:
        """c = pixel position along the category axis; val = data value."""
        return (self.v(val), c) if self.horizontal else (c, self.v(val))

    def seg(self, c0, v0, c1, v1, *children, **kw) -> str:
        (x0, y0), (x1, y1) = self.pt(c0, v0), self.pt(c1, v1)
        return svg.el("line", list(children) or None, x1=float(x0), y1=float(y0), x2=float(x1), y2=float(y1), **kw)

    def rect(self, c0, c1, v0, v1, *children, **kw) -> str:
        (xa, ya), (xb, yb) = self.pt(c0, v0), self.pt(c1, v1)
        return svg.el("rect", list(children) or None, x=float(min(xa, xb)), y=float(min(ya, yb)),
                      width=float(abs(xb - xa)), height=float(abs(yb - ya)), **kw)


# ---------- labels ----------
class Placer:
    """Greedy collision-aware label placement inside a bounding rectangle."""

    def __init__(self, bounds: Rect, pad: float = 2.0):
        self.bounds, self.pad, self.boxes = bounds, pad, []

    def block(self, x0, y0, x1, y1) -> None:
        self.boxes.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def block_point(self, x, y, r) -> None:
        self.block(x - r, y - r, x + r, y + r)

    def block_path(self, pts, every: float = 6.0, r: float = 1.5) -> None:
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(xb - xa, yb - ya) / every))
            for k in range(n + 1):
                t = k / n
                self.block_point(xa + (xb - xa) * t, ya + (yb - ya) * t, r)

    def _free(self, box) -> bool:
        b, p = self.bounds, self.pad
        if box[0] < b.x or box[2] > b.x1 or box[1] < b.y or box[3] > b.y1:
            return False
        return all(box[2] + p <= o[0] or box[0] - p >= o[2] or box[3] + p <= o[1] or box[1] - p >= o[3]
                   for o in self.boxes)

    def candidates(self, x, y, w, size, r):
        asc, desc = size * 0.78, size * 0.24
        g = r + 4
        return [
            ("start", x + g, y + size * 0.35),            # right
            ("end", x - g, y + size * 0.35),              # left
            ("middle", x, y - g - desc),                  # above
            ("middle", x, y + g + asc),                   # below
            ("start", x + g * 0.7, y - g * 0.7 - desc),   # upper right
            ("end", x - g * 0.7, y - g * 0.7 - desc),     # upper left
            ("start", x + g * 0.7, y + g * 0.7 + asc),    # lower right
            ("end", x - g * 0.7, y + g * 0.7 + asc),      # lower left
        ]

    def place_box(self, x, y, w, h, r=4.0, force=False):
        """Place a w×h block near (x, y), trying rings of growing distance; returns its top-left or None."""
        first = None
        for g in (r + 4, r + 14, r + 28, r + 48):
            cands = [(x - w / 2, y - g - h), (x + g, y - h / 2), (x - g - w, y - h / 2), (x - w / 2, y + g),
                     (x + g * 0.7, y - g * 0.7 - h), (x - g * 0.7 - w, y - g * 0.7 - h),
                     (x + g * 0.7, y + g * 0.7), (x - g * 0.7 - w, y + g * 0.7)]
            first = first or cands[0]
            for x0, y0 in cands:
                if self._free((x0, y0, x0 + w, y0 + h)):
                    self.boxes.append((x0, y0, x0 + w, y0 + h))
                    return x0, y0
        if not force:
            return None
        b = self.bounds
        x0 = min(max(first[0], b.x), b.x1 - w)
        y0 = max(first[1], b.y)
        self.boxes.append((x0, y0, x0 + w, y0 + h))
        return x0, y0

    def place(self, x, y, s, size=FONT_LABEL, family="sans", weight=600, r=4.0, force=False):
        w = textlib.width(s, size, family, weight)
        cands = self.candidates(x, y, w, size, r)
        for anchor, tx, ty in cands:
            x0 = tx if anchor == "start" else tx - w if anchor == "end" else tx - w / 2
            box = (x0, ty - size * 0.8, x0 + w, ty + size * 0.25)
            if self._free(box):
                self.boxes.append(box)
                return anchor, tx, ty
        if not force:
            return None
        anchor, tx, ty = cands[0]
        b = self.bounds
        if tx + w > b.x1:
            anchor, tx, ty = cands[1]
        x0 = tx if anchor == "start" else tx - w
        self.boxes.append((x0, ty - size * 0.8, x0 + w, ty + size * 0.25))
        return anchor, tx, ty


# ---------- keys ----------
def ramp_key(ctx, x_right: float, y: float, title: str, lo_label: str, hi_label: str,
             colors: list[str], sw: float = 16, sh: float = 9) -> None:
    """Discrete color-ramp key, right-aligned at x_right, swatch row top at y (no gradients)."""
    n = len(colors)
    lo_w = textlib.width(lo_label, FONT_TICK - 1, "mono")
    x0 = x_right - textlib.width(hi_label, FONT_TICK - 1, "mono") - 6 - n * sw
    out = []
    for i, col in enumerate(colors):
        out.append(svg.el("rect", x=float(x0 + i * sw), y=float(y), width=float(sw), height=float(sh), fill=col))
    out.append(svg.el("rect", x=float(x0), y=float(y), width=float(n * sw), height=float(sh), fill="none",
                      stroke=ctx.c("rule-solid"), stroke_width=0.75))
    out.append(ctx.mono(x0 - 6, y + sh - 1, lo_label, size=FONT_TICK - 1, role="muted", anchor="end"))
    out.append(ctx.mono(x0 + n * sw + 6, y + sh - 1, hi_label, size=FONT_TICK - 1, role="muted"))
    out.append(ctx.label(x0 - 12 - lo_w, y + sh - 1, title.upper(), size=FONT_AXIS_TITLE, role="soft",
                         anchor="end", weight=500, family="mono", letter_spacing="0.12em"))
    ctx.add(svg.g(out, class_="key"))


def ols(xs, ys) -> tuple[float, float]:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    vx = sum((a - mx) ** 2 for a in xs)
    slope = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / vx if vx else 0.0
    return slope, my - slope * mx
