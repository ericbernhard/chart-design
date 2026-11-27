"""Bullet graph (Stephen Few): a measure bar against a target, over qualitative range bands."""
from __future__ import annotations

from .. import svg
from .. import fmt as fmtlib
from .. import text as textlib
from ..ctx import FONT_LABEL, FONT_VALUE, SpecError
from ..scales import Linear

META = {
    "slug": "bullet",
    "name": "Bullet graph",
    "family": "ranking",
    "encoding": "length + position (target)",
    "best_for": "Progress of several KPIs against their targets, with bands for poor / fair / good",
    "read": "Each row is one measure. The dark bar is the actual value, measured from zero. The short vertical line is the target. The grey bands behind mark qualitative ranges, darkest = poor.",
    "why": "Few designed the bullet graph to replace dashboard gauges: the same information (value, target, good/bad ranges) in a strip a fraction of the size, using length from zero, the most accurate encoding after position.",
    "watch": "The measure bar is a length, so every scale starts at zero. Rows have their own scales unless they share units; don't compare bar lengths across rows with different scales. Keep the bands to 2–5 greys, never traffic-light colors.",
}


def _row_fmt(ctx, label: str):
    fmts = ctx.opt.get("formats", {})
    if not isinstance(fmts, dict):
        raise SpecError("bullet: options.formats must map measure name -> number format")
    return fmts.get(label) or ctx.spec.get("format")


def render(ctx) -> None:
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError("bullet: `data` must be a non-empty list of measure rows")
    xcol, ycol, tcol = ctx.field("x"), ctx.field("y"), ctx.field("target", required=False)
    rcols = ctx.enc.get("ranges", [])
    if not isinstance(rcols, list) or not rcols:
        raise SpecError("bullet: `encoding.ranges` must list 1-5 columns holding each band's upper bound, "
                        "poor first (e.g. [\"poor\", \"fair\", \"good\"])")
    if len(rcols) > 5:
        raise SpecError("bullet: at most 5 range bands; more greys can't be told apart")
    for c in rcols:
        if c not in ctx.data[0]:
            raise SpecError(f"bullet: encoding.ranges column {c!r} is not in the data (have: {', '.join(ctx.data[0])})")
    ucol = ctx.field("unit", required=False)
    rows = []
    for i, r in enumerate(ctx.data):
        def num(col, required=True):
            v = r.get(col)
            if v is None and not required:
                return None
            try:
                return float(v)
            except (TypeError, ValueError) as exc:
                raise SpecError(f"bullet: row {i} column {col!r} = {v!r} is not numeric") from exc
        bounds = [num(c) for c in rcols]
        if any(b2 < b1 for b1, b2 in zip(bounds, bounds[1:])):
            raise SpecError(f"bullet: row {i} ranges {bounds} must rise from poor to good (each an upper bound)")
        val = num(ycol)
        if val < 0:
            raise SpecError(f"bullet: row {i} value {val:g} is negative; a bullet measure is a length from zero")
        rows.append({"label": str(r.get(xcol)), "v": val, "t": num(tcol, False) if tcol else None,
                     "bounds": bounds, "unit": str(r.get(ucol)) if ucol and r.get(ucol) else ""})
    for f in ctx.focus:
        if f not in [r["label"] for r in rows]:
            raise SpecError(f"bullet: focus {f!r} is not a measure")
    ctx.svg_attrs["baseline-zero"] = "true"
    shared = bool(ctx.opt.get("shared_scale", False))

    n = len(rows)
    label_w = max(max(textlib.width(r["label"], FONT_LABEL, "sans", 600) for r in rows),
                  max(textlib.width(r["unit"], 10, "mono") for r in rows))
    vtxt = [fmtlib.format_number(r["v"], _row_fmt(ctx, r["label"])) for r in rows]
    ttxt = [("target " + fmtlib.format_number(r["t"], _row_fmt(ctx, r["label"]))) if r["t"] is not None else ""
            for r in rows]
    val_w = max(max(textlib.width(t, FONT_VALUE + 1, "mono") for t in vtxt),
                max(textlib.width(t, 10, "mono") for t in ttxt))
    range_labels = ctx.opt.get("range_labels")
    if range_labels is not None and (not isinstance(range_labels, list) or len(range_labels) != len(rcols)):
        raise SpecError(f"bullet: options.range_labels needs {len(rcols)} names, one per band")
    top = 46 if range_labels else 24
    plot = ctx.plot_rect(left=24 + label_w + 20, right=24 + val_w + 20, top=top, bottom=8)
    pitch = min(92.0, plot.h / n)
    band_h = min(26.0, pitch * 0.42)
    gmax = max(max(r["bounds"][-1], r["v"], r["t"] or 0) for r in rows)
    alphas = [0.36 - k * (0.26 / max(1, len(rcols) - 1)) for k in range(len(rcols))] if len(rcols) > 1 else [0.2]

    for i, r in enumerate(rows):
        y0 = plot.y + i * pitch + (pitch - band_h - 18) / 2
        cy = y0 + band_h / 2
        hi = gmax if shared else max(r["bounds"][-1], r["v"], r["t"] or 0)
        # the scale ends where the last band ends (Few): no nice-rounding past the data
        x = Linear([0, hi], [plot.x, plot.x1], nice_ticks=False, zero=True, count=5)
        sid = "shared" if shared else f"row{i}"
        focal = ctx.is_focus(r["label"])
        prev = 0.0
        bounds = r["bounds"][:-1] + [max(r["bounds"][-1], hi)]
        for k, b in enumerate(bounds):
            ctx.add(svg.el("rect", svg.title(f"{r['label']}: {(range_labels or [''] * 9)[k] or 'band'} up to {b:,.10g}"),
                           x=float(x(prev)), y=float(y0), width=float(x(b) - x(prev)), height=float(band_h),
                           fill=ctx.alpha("muted", alphas[k]), class_="range"))
            if range_labels and i == 0:
                mid = (x(prev) + x(b)) / 2
                lab = textlib.truncate(range_labels[k], x(b) - x(prev) - 4, 10, "mono")
                ctx.add(ctx.mono(mid, y0 - 8, lab, size=10, role="soft", anchor="middle"))
            prev = b
        mh = band_h / 3
        tip = f"{r['label']}: {r['v']:,.10g}" + (f" (target {r['t']:,.10g})" if r["t"] is not None else "")
        ctx.add(svg.el("rect", svg.title(tip), x=float(x(0)), y=float(cy - mh / 2), width=float(x(r["v"]) - x(0)),
                       height=float(mh), fill=ctx.mark(r["label"]),
                       **ctx.len_attrs(r["v"], sid, "x")))
        if r["t"] is not None:
            tx = x(r["t"])
            ctx.add(svg.el("line", svg.title(f"{r['label']} target: {r['t']:,.10g}"), x1=float(tx), x2=float(tx),
                           y1=float(cy - band_h * 0.36), y2=float(cy + band_h * 0.36), stroke=ctx.c("link"),
                           stroke_width=3, class_="target"))
            ctx.anchor(f"{r['label']}:target", tx, cy - band_h * 0.36)
        ctx.anchor(r["label"], x(r["v"]), cy)
        # ticks under each bullet (or only the last one on a shared scale)
        if not shared or i == n - 1:
            f = fmtlib.tick_formatter(_row_fmt(ctx, r["label"]), x.step)
            out = []
            for t in x.ticks():
                out.append(svg.el("line", x1=float(x(t)), x2=float(x(t)), y1=float(y0 + band_h),
                                  y2=float(y0 + band_h + 4), stroke=ctx.c("rule-solid"), stroke_width=1))
                lab = f(t)
                w = textlib.width(lab, 10, "mono")
                anchor = "end" if x(t) + w / 2 > plot.x1 + 2 else "middle"
                out.append(ctx.mono(x(t), y0 + band_h + 16, lab, size=10, anchor=anchor))
            ctx.add(svg.g(out, class_="axis"))
        ctx.add(ctx.label(plot.x - 20, cy + (0 if r["unit"] else 4), r["label"], size=FONT_LABEL,
                          role="accent" if focal else "ink", anchor="end"))
        if r["unit"]:
            ctx.add(ctx.mono(plot.x - 20, cy + 13, r["unit"], size=10, role="soft", anchor="end"))
        ctx.add(ctx.mono(plot.x1 + 20, cy + (0 if ttxt[i] else 4), vtxt[i], size=FONT_VALUE + 1,
                         role="accent" if focal else "ink", weight=500))
        if ttxt[i]:
            ctx.add(ctx.mono(plot.x1 + 20, cy + 13, ttxt[i], size=10, role="link"))
