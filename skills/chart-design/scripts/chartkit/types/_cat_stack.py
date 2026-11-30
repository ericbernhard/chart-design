"""Shared renderer for stacked-bar (values) and percent-stacked-bar (shares of each bar's total)."""
from __future__ import annotations

from .. import axes, svg
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Band, Linear
from ._cat_bars import series_color, sort_categories, table
from ._cat_common import mono_w, sans_w, spread


def render_stack(ctx, slug: str, normalize: bool) -> None:
    cats, series, cells = table(ctx, slug, allow_negative=False)
    focus = [s for s in series if ctx.is_focus(s)]
    series = focus + [s for s in series if s not in focus]        # focal series sits on the baseline
    totals = {c: sum(cells.get((c, s), 0.0) for s in series) for c in cats}
    if any(t <= 0 for t in totals.values()):
        bad = next(c for c, t in totals.items() if t <= 0)
        raise SpecError(f"{slug}: category {bad!r} sums to zero; drop it or give it values")
    if normalize:
        ref = focus[0] if focus else series[0]
        key = lambda c: cells.get((c, ref), 0) / totals[c]  # noqa: E731
    else:
        key = lambda c: totals[c]  # noqa: E731
    cats = sort_categories(ctx, slug, cats, key, default="desc" if (focus or not normalize) else "none")
    color = series_color(ctx, series)
    ctx.svg_attrs["baseline-zero"] = "true"
    horizontal = ctx.opt.get("orientation", "horizontal" if (len(cats) > 5 or normalize) else "vertical") == "horizontal"
    shares = _rounded_shares(cats, series, cells, totals) if normalize else {}
    value_of = (lambda c, s: cells[(c, s)] / totals[c]) if normalize else (lambda c, s: cells[(c, s)])
    label_of = (lambda c, s, v: f"{shares[(c, s)]}%") if normalize else (lambda c, s, v: ctx.fmt(v))
    scale_id = "share" if normalize else "value"
    domain = [0, 1] if normalize else [0, max(totals.values())]
    args = (ctx, cats, series, cells, totals, color, value_of, label_of, scale_id, domain, normalize)
    (_horizontal if horizontal else _vertical)(*args)


def _segments(cats, series, cells, value_of):
    for c in cats:
        acc = 0.0
        for s in series:
            if (c, s) not in cells:
                continue
            v = value_of(c, s)
            yield c, s, acc, v
            acc += v


def _tip(c, s, cells, totals):
    v = cells[(c, s)]
    return svg.title(f"{c} · {s}: {v:g} of {totals[c]:g} ({v / totals[c] * 100:.2f}%)")


def _horizontal(ctx, cats, series, cells, totals, color, value_of, label_of, scale_id, domain, normalize) -> None:
    left = 24 + ctx.label_width(cats) + 14
    right = 24 + (0 if normalize else max(mono_w(ctx.fmt(t), FONT_VALUE) for t in totals.values()) + 10)

    def layout():
        plot = ctx.plot_rect(left=left, right=right + float(ctx.opt.get("callout_space", 0)), top=40, bottom=36)
        return plot, Linear(domain, [plot.x, plot.x1], zero=True), Band(cats, [plot.y, plot.y1], padding_inner=0.3,
                                                                          padding_outer=0.1)

    plot, x, band = layout()
    # series names centered over the top bar's segments, else a legend; a legend needs its band
    # reserved before layout, so register it and lay out again
    top = cats[0]
    segs = [(s, x(acc), x(acc + v)) for c, s, acc, v in _segments([top], series, cells, value_of)]
    fits = len(segs) == len(series) and all(sans_w(s, FONT_LABEL - 1) <= x1 - x0 + 4 for s, x0, x1 in segs)
    if not fits:
        for s in series:
            ctx.legend(s, color(s))
        plot, x, band = layout()
    if normalize:
        _pct_ticks(ctx, x, plot, vertical=False)
    else:
        axes.x_linear(ctx, x, plot, title=ctx.opt.get("value_title"))
    axes.y_band(ctx, band, plot)
    for c, s, acc, v in _segments(cats, series, cells, value_of):
        fill = color(s)
        x0, x1 = x(acc), x(acc + v)
        y = band(c)
        ctx.add(svg.el("rect", _tip(c, s, cells, totals), x=float(x0), y=float(y), width=float(x1 - x0),
                       height=float(band.bandwidth), fill=fill, stroke=ctx.c("paper"), stroke_width=1,
                       **ctx.len_attrs(v, scale_id, "x")))
        lab = label_of(c, s, v)
        if x1 - x0 >= mono_w(lab, FONT_VALUE) + 8 and band.bandwidth >= 14:
            ctx.add_overlay(ctx.mono((x0 + x1) / 2, y + band.bandwidth / 2 + 4, lab, size=FONT_VALUE,
                                     role=ctx.text_on(fill), anchor="middle", weight=500))
        ctx.anchor(f"{c}|{s}", (x0 + x1) / 2, y - 4)
    for c in cats:
        cy = band.center(c)
        if not normalize:
            ctx.add_overlay(ctx.mono(x(totals[c]) + 6, cy + 4, ctx.fmt(totals[c]), size=FONT_VALUE, role="ink",
                                     weight=500))
            ctx.anchor(c, x(totals[c]) + 12 + mono_w(ctx.fmt(totals[c]), FONT_VALUE), cy)
        else:
            ctx.anchor(c, plot.x1 + 6, cy)
    axes.baseline(ctx, plot, x=x(0))
    if fits:
        for s, *_ in segs:
            x0, x1 = next((x(acc), x(acc + v)) for c, s2, acc, v in _segments([top], series, cells, value_of) if s2 == s)
            ctx.add_overlay(ctx.label((x0 + x1) / 2, band(top) - 8, s, size=FONT_LABEL - 1,
                                      role=color(s), anchor="middle"))


def _vertical(ctx, cats, series, cells, totals, color, value_of, label_of, scale_id, domain, normalize) -> None:
    name_w = max(sans_w(s, FONT_LABEL - 1) for s in series)
    plot = ctx.plot_rect(left=64, right=36 + name_w + float(ctx.opt.get("callout_space", 0)), top=36, bottom=36)
    y = Linear(domain, [plot.y1, plot.y], zero=True)
    plot.x = 24 + axes.tick_label_width(ctx, y) + 12
    plot.w = ctx.W - plot.x - (36 + name_w + float(ctx.opt.get("callout_space", 0)))
    band = Band(cats, [plot.x, plot.x1], padding_inner=0.32, padding_outer=0.12)
    if normalize:
        _pct_ticks(ctx, y, plot, vertical=True)
    else:
        axes.y_linear(ctx, y, plot)
        if ctx.opt.get("value_title"):
            axes.axis_title(ctx, ctx.opt["value_title"], 24, plot.y - 20)
    axes.x_band(ctx, band, plot)
    for c, s, acc, v in _segments(cats, series, cells, value_of):
        fill = color(s)
        y0, y1 = y(acc), y(acc + v)
        x = band(c)
        ctx.add(svg.el("rect", _tip(c, s, cells, totals), x=float(x), y=float(y1), width=float(band.bandwidth),
                       height=float(y0 - y1), fill=fill, stroke=ctx.c("paper"), stroke_width=1,
                       **ctx.len_attrs(v, scale_id, "y")))
        lab = label_of(c, s, v)
        if y0 - y1 >= 16 and band.bandwidth >= mono_w(lab, FONT_VALUE) + 6:
            ctx.add_overlay(ctx.mono(x + band.bandwidth / 2, (y0 + y1) / 2 + 4, lab, size=FONT_VALUE,
                                     role=ctx.text_on(fill), anchor="middle", weight=500))
        ctx.anchor(f"{c}|{s}", x + band.bandwidth, (y0 + y1) / 2)
    for c in cats:
        if not normalize:
            ctx.add_overlay(ctx.mono(band.center(c), y(totals[c]) - 7, ctx.fmt(totals[c]), size=FONT_VALUE, role="ink",
                                     anchor="middle", weight=500))
        ctx.anchor(c, band.center(c), y(totals[c] if not normalize else 1) - 22)
    axes.baseline(ctx, plot, y=y(0))
    # series names to the right of the last bar, at each segment's middle, nudged apart
    last = cats[-1]
    mids = [(s, (y(acc) + y(acc + v)) / 2) for c, s, acc, v in _segments([last], series, cells, value_of)]
    placed = spread(mids, 15, plot.y + 4, plot.y1)
    lx = band(last) + band.bandwidth + 10
    for s, my in mids:
        ty = placed[s]
        if abs(ty - my) > 2:
            ctx.add(svg.el("line", x1=float(lx - 8), x2=float(lx - 2), y1=float(my), y2=float(ty), stroke=ctx.c("rule-solid"),
                           stroke_width=1))
        ctx.add_overlay(ctx.label(lx, ty + 4, s, size=FONT_LABEL - 1, role=color(s)))
        ctx.anchor(s, lx + sans_w(s, FONT_LABEL - 1) + 6, ty)


def _pct_ticks(ctx, scale, plot, vertical: bool) -> None:
    out = []
    for t in (0, 0.25, 0.5, 0.75, 1.0):
        p = scale(t)
        if vertical:
            out.append(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(p), y2=float(p),
                              stroke=ctx.c("rule-solid") if t == 0 else ctx.c("rule"), stroke_width=1))
            out.append(ctx.mono(plot.x - 8, p + 4, f"{t * 100:.0f}%", anchor="end"))
        else:
            out.append(svg.el("line", x1=float(p), x2=float(p), y1=float(plot.y), y2=float(plot.y1),
                              stroke=ctx.c("rule-solid") if t == 0 else ctx.c("rule"), stroke_width=1))
            out.append(ctx.mono(p, plot.y1 + 18, f"{t * 100:.0f}%", anchor="middle"))
    ctx.add(svg.g(out, class_="axis"))


def _rounded_shares(cats, series, cells, totals) -> dict:
    """Whole-percent labels that add to exactly 100 per bar (largest-remainder rounding)."""
    out = {}
    for c in cats:
        keys = [s for s in series if (c, s) in cells]
        raw = {s: cells[(c, s)] / totals[c] * 100 for s in keys}
        floor = {s: int(raw[s]) for s in keys}
        short = 100 - sum(floor.values())
        for s in sorted(keys, key=lambda k: raw[k] - floor[k], reverse=True)[:short]:
            floor[s] += 1
        out.update({(c, s): v for s, v in floor.items()})
    return out
