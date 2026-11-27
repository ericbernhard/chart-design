"""2-D density: a Gaussian-kernel density surface drawn as filled contour bands (highest-density regions)."""
from __future__ import annotations

import math
from collections import defaultdict

from .. import stats, svg
from .. import text as textlib
from ..ctx import FONT_AXIS_TITLE, FONT_TICK, SpecError
from . import _dist_common as dc

META = {
    "slug": "density-2d",
    "name": "2-D density plot",
    "family": "correlation",
    "encoding": "position × position + color (density band, sequential)",
    "best_for": "Where a few hundred or more (x, y) observations concentrate, including several separate clusters",
    "read": "Shaded bands are contour regions of a smoothed density. The darkest band holds the densest quarter of "
            "the observations, the lightest band encloses 90% of them; anything outside is sparse.",
    "why": "Smoothing turns an overplotted cloud into readable regions, and labelling bands by the share of points "
           "they hold makes the shading mean something concrete instead of an abstract 'density'.",
    "watch": "Smoothing can bridge two clusters or invent a blob from a handful of points; keep n in the hundreds "
             "and tune `bw_adjust`. Overlay the raw points (`show_points`) so the reader can check the surface.",
}

MASSES = (0.9, 0.75, 0.5, 0.25)

# marching squares: corner bits tl=8 tr=4 br=2 bl=1 → pairs of crossed edges (T, B, L, R)
_TABLE = {1: [("L", "B")], 2: [("B", "R")], 3: [("L", "R")], 4: [("T", "R")], 6: [("T", "B")],
          7: [("L", "T")], 8: [("L", "T")], 9: [("T", "B")], 11: [("T", "R")], 12: [("L", "R")],
          13: [("B", "R")], 14: [("L", "B")]}


def _grid(points, x0, y0, cols, rows, cs, hx, hy):
    f = [[0.0] * cols for _ in range(rows)]
    for px, py in points:
        c0, c1 = max(1, int((px - 3 * hx - x0) / cs)), min(cols - 2, int((px + 3 * hx - x0) / cs) + 1)
        r0, r1 = max(1, int((py - 3 * hy - y0) / cs)), min(rows - 2, int((py + 3 * hy - y0) / cs) + 1)
        kx = [math.exp(-0.5 * ((x0 + c * cs - px) / hx) ** 2) for c in range(c0, c1 + 1)]
        for r in range(r0, r1 + 1):
            ky = math.exp(-0.5 * ((y0 + r * cs - py) / hy) ** 2)
            row = f[r]
            for i, c in enumerate(range(c0, c1 + 1)):
                row[c] += ky * kx[i]
    return f  # border nodes stay 0, so every contour closes


def _sample(f, x0, y0, cs, px, py) -> float:
    c, r = (px - x0) / cs, (py - y0) / cs
    ci, ri = int(c), int(r)
    tc, tr = c - ci, r - ri
    a, b = f[ri][ci], f[ri][ci + 1]
    d, e = f[ri + 1][ci], f[ri + 1][ci + 1]
    return (a * (1 - tc) + b * tc) * (1 - tr) + (d * (1 - tc) + e * tc) * tr


def _rings(f, level, x0, y0, cs):
    rows, cols = len(f), len(f[0])

    def where(e):
        kind, r, c = e
        if kind == "h":
            a, b = f[r][c], f[r][c + 1]
            return x0 + (c + (level - a) / (b - a)) * cs, y0 + r * cs
        a, b = f[r][c], f[r + 1][c]
        return x0 + c * cs, y0 + (r + (level - a) / (b - a)) * cs

    adj = defaultdict(list)
    for r in range(rows - 1):
        for c in range(cols - 1):
            tl, tr = f[r][c] >= level, f[r][c + 1] >= level
            br, bl = f[r + 1][c + 1] >= level, f[r + 1][c] >= level
            idx = tl * 8 + tr * 4 + br * 2 + bl
            if idx in (0, 15):
                continue
            edges = {"T": ("h", r, c), "B": ("h", r + 1, c), "L": ("v", r, c), "R": ("v", r, c + 1)}
            if idx in (5, 10):
                center = (f[r][c] + f[r][c + 1] + f[r + 1][c + 1] + f[r + 1][c]) / 4 >= level
                pairs = ([("L", "T"), ("B", "R")] if center else [("T", "R"), ("L", "B")]) if idx == 5 else \
                        ([("T", "R"), ("L", "B")] if center else [("L", "T"), ("B", "R")])
            else:
                pairs = _TABLE[idx]
            for a, b in pairs:
                adj[edges[a]].append(edges[b])
                adj[edges[b]].append(edges[a])
    seen, rings = set(), []
    for start in adj:
        if start in seen:
            continue
        ring, prev, cur = [start], None, start
        seen.add(start)
        while True:
            nxt = next((e for e in adj[cur] if e != prev), adj[cur][0])
            if nxt == start or nxt in seen:
                break
            ring.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        if len(ring) >= 3:
            rings.append([where(e) for e in ring])
    return rings


def render(ctx) -> None:
    dc.require_rows(ctx, 30)
    xs, ys = dc.nums(ctx, "x"), dc.nums(ctx, "y")
    dc.check_focus(ctx, ["peak"], "region (density-2d's focal key is \"peak\", the densest point)")
    adj = dc.opt_num(ctx, "bw_adjust", 1.0, lo=0.2, hi=4)
    cs = dc.opt_num(ctx, "cell", 4, lo=2, hi=12)
    plot, x, y = dc.xy_frame(ctx, xs, ys, top=56, pad=0.12, x_title=ctx.opt.get("x_title"),
                             y_title_s=ctx.opt.get("y_title"))
    dc.coord_anchors(ctx, x, y)
    pts = [(x(a), y(b)) for a, b in zip(xs, ys)]
    hx = stats.silverman_bandwidth([p[0] for p in pts]) * adj
    hy = stats.silverman_bandwidth([p[1] for p in pts]) * adj
    if hx <= 0 or hy <= 0:
        raise SpecError("density-2d: x or y has no spread; a density surface needs variation in both")
    x0, y0 = plot.x - cs, plot.y - cs
    cols, rows = int(plot.w / cs) + 3, int(plot.h / cs) + 3
    f = _grid(pts, x0, y0, cols, rows, cs, hx, hy)
    dens = sorted(_sample(f, x0, y0, cs, px, py) for px, py in pts)
    levels = [stats.quantile(dens, 1 - m) for m in MASSES]  # ascending: 90% region first

    clip = ctx.uid("clip")
    ctx.add(svg.el("clipPath", svg.el("rect", x=float(plot.x), y=float(plot.y), width=float(plot.w),
                                      height=float(plot.h)), id=clip))
    colors = [ctx.seq(t) for t in (0.22, 0.42, 0.64, 0.86)]
    bands = []
    for m, lev, col in zip(MASSES, levels, colors):
        rings = _rings(f, lev, x0, y0, cs)
        d = " ".join(svg.path_d(r, close=True) for r in rings)
        bands.append(svg.el("path", svg.title(f"Densest region holding {m:.0%} of observations"), d=d, fill=col,
                            fill_rule="evenodd", stroke=ctx.alpha("ink", 0.35), stroke_width=0.75))
    ctx.add(svg.g(bands, clip_path=f"url(#{clip})"))
    if ctx.opt.get("show_points", False):
        ctx.add(svg.g([svg.el("circle", cx=float(px), cy=float(py), r=1.6, fill=ctx.c("ink"), fill_opacity=0.45)
                       for px, py in pts]))
    r_pk, c_pk = max(((r, c) for r in range(rows) for c in range(cols)), key=lambda rc: f[rc[0]][rc[1]])
    pk = (x0 + c_pk * cs, y0 + r_pk * cs)
    ctx.anchor("peak", *pk)
    if ctx.is_focus("peak"):
        ctx.add(svg.el("circle", svg.title(f"Densest point: {dc.fmt(ctx, x.invert(pk[0]), 'x')}, "
                                           f"{dc.fmt(ctx, y.invert(pk[1]), 'y')}"),
                       cx=float(pk[0]), cy=float(pk[1]), r=4.5, fill=ctx.c("accent"), stroke=ctx.c("paper"),
                       stroke_width=1))
    _key(ctx, plot, colors)


def _key(ctx, plot, colors) -> None:
    """Swatches labelled by the share of observations each contour encloses, top-right above the plot."""
    labels = [f"{m:.0%}" for m in MASSES]
    sw, gap = 14, 8
    widths = [sw + 4 + textlib.width(s, FONT_TICK - 1, "mono") for s in labels]
    x = plot.x1 - sum(widths) - gap * (len(widths) - 1)
    yk = plot.y - 38
    title = ctx.opt.get("key_title", "Share of points inside")
    out = [ctx.label(x - 10, yk + 9, title.upper(), size=FONT_AXIS_TITLE, role="soft", anchor="end", weight=500,
                     family="mono", letter_spacing="0.12em")]
    for col, s, w in zip(colors, labels, widths):
        out.append(svg.el("rect", x=float(x), y=float(yk), width=float(sw), height=10.0, fill=col,
                          stroke=ctx.alpha("ink", 0.35), stroke_width=0.75))
        out.append(ctx.mono(x + sw + 4, yk + 9, s, size=FONT_TICK - 1, role="muted"))
        x += w + gap
    ctx.add(svg.g(out, class_="key"))
