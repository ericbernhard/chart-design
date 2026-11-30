"""Assemble a finished <svg>: accessible header, marks, callouts, legend, source line."""
from __future__ import annotations

from . import svg
from . import text as textlib
from .ctx import FONT_CALLOUT, FONT_LABEL, FONT_SOURCE, LEGEND_BAND, SOURCE_BAND, Ctx, SpecError

MAX_CALLOUTS = 2


def _callouts(ctx: Ctx) -> list[str]:
    notes = ctx.spec.get("annotations", [])
    if len(notes) > MAX_CALLOUTS:
        raise SpecError(f"{len(notes)} annotations; the budget is {MAX_CALLOUTS} callouts per chart")
    out = []
    for i, note in enumerate(notes):
        target = str(note.get("target", ""))
        if target not in ctx.anchors:
            have = ", ".join(sorted(ctx.anchors)[:12]) or "none"
            raise SpecError(f"annotation {i}: target {target!r} has no anchor in this chart (anchors: {have})")
        ax, ay = ctx.anchors[target]
        dx, dy = float(note.get("dx", 28)), float(note.get("dy", -36))
        width = float(note.get("width", 210))
        fam = ctx.kind("title")
        lines = textlib.wrap(note["text"], width, FONT_CALLOUT, fam, max_lines=99)
        if len(lines) > 3:
            raise SpecError(f"annotation {i}: text needs {len(lines)} lines at width {width:g}; "
                            "callouts get 3 lines max. Shorten it or raise `width`.")
        tw = max(textlib.width(ln, FONT_CALLOUT, fam, 500) for ln in lines)
        tx, anchor = ax + dx, "start"
        if dx < 0 or tx + tw > ctx.W - 16:
            tx, anchor = ax - abs(dx), "end"
        x0 = tx - tw if anchor == "end" else tx
        if x0 < 4 or x0 + tw > ctx.W - 4:
            raise SpecError(f"annotation {i}: text would run off the chart (x {x0:.0f} to {x0 + tw:.0f} of "
                            f"{ctx.W}). Make `dx` smaller, flip its sign, or lower `width`.")
        ty = ay + dy
        block_h = FONT_CALLOUT * 1.25 * len(lines)
        ty = max(18 + FONT_CALLOUT, min(ty, ctx.H - SOURCE_BAND - block_h))
        # leader: from the text block edge to 7px short of the anchor
        lx = tx - 6 if anchor == "start" else tx + 6
        ly = ty - FONT_CALLOUT * 0.35 + (block_h - FONT_CALLOUT * 1.25) / 2
        vx, vy = ax - lx, ay - ly
        dist = max(1e-6, (vx * vx + vy * vy) ** 0.5)
        ex, ey = ax - vx / dist * 7, ay - vy / dist * 7
        out.append(svg.el("line", x1=float(lx), y1=float(ly), x2=float(ex), y2=float(ey),
                          stroke=ctx.c("soft"), stroke_width=1, class_="callout-leader"))
        out.append(svg.el("circle", cx=float(ax), cy=float(ay), r=2.5, fill=ctx.c("ink")))
        tspans = "".join(
            svg.el("tspan", svg.esc(ln), x=float(tx), dy=None if k == 0 else f"{FONT_CALLOUT * 1.25:g}")
            for k, ln in enumerate(lines))
        out.append(svg.el("text", tspans, x=float(tx), y=float(ty), fill=ctx.c("ink"), font_size=FONT_CALLOUT,
                          font_family=ctx.c("font-title"), font_style="italic" if fam == "serif" else None,
                          font_weight=None if fam == "serif" else 500,
                          text_anchor=None if anchor == "start" else "end", class_="callout"))
    return out


def _legend(ctx: Ctx) -> list[str]:
    if not ctx.legend_items:
        return []
    y = ctx.H - SOURCE_BAND - LEGEND_BAND / 2
    x = float(ctx.spec.get("options", {}).get("legend_x", 24))
    out = [svg.el("line", x1=24.0, x2=float(ctx.W - 24), y1=float(y - LEGEND_BAND / 2 + 2),
                  y2=float(y - LEGEND_BAND / 2 + 2), stroke=ctx.c("rule"), stroke_width=1)]
    for label, color, kind in ctx.legend_items:
        if kind == "line":
            out.append(svg.el("line", x1=x, x2=x + 18, y1=float(y), y2=float(y), stroke=color, stroke_width=2.5))
            kw = 18
        elif kind == "dot":
            out.append(svg.el("circle", cx=x + 5, cy=float(y), r=5, fill=color))
            kw = 10
        elif kind == "hollow":
            out.append(svg.el("circle", cx=x + 5, cy=float(y), r=4.5, fill=ctx.c("paper"), stroke=color, stroke_width=1.5))
            kw = 10
        elif kind == "dash":
            out.append(svg.el("line", x1=x, x2=x + 18, y1=float(y), y2=float(y), stroke=color, stroke_width=1.5,
                              stroke_dasharray="4,3"))
            kw = 18
        else:
            out.append(svg.el("rect", x=x, y=float(y - 5), width=10, height=10, fill=color))
            kw = 10
        out.append(ctx.label(x + kw + 6, y + 4, label, size=FONT_LABEL - 1, weight=500))
        x += kw + 6 + textlib.width(label, FONT_LABEL - 1, "sans", 500) + 22
    return out


def _source(ctx: Ctx) -> str:
    src = ctx.spec.get("source")
    if not src:
        raise SpecError("`source` is required: every chart discloses where its data came from (rule 20)")
    bits = [f"Source: {src}"]
    if ctx.spec.get("units"):
        bits.append(f"Units: {ctx.spec['units']}")
    if ctx.spec.get("period"):
        bits.append(str(ctx.spec["period"]))
    line = " · ".join(bits)
    line = textlib.truncate(line, ctx.W - 48, FONT_SOURCE, "mono")
    out = ctx.mono(24, ctx.H - 12, line, size=FONT_SOURCE, role="soft", class_="source")
    if ctx.spec.get("note"):
        note = textlib.truncate(str(ctx.spec["note"]), ctx.W / 2 - 24, FONT_SOURCE, "mono")
        out += ctx.mono(ctx.W - 24, ctx.H - 12, note, size=FONT_SOURCE, role="soft", anchor="end", class_="note")
    return out


def compose(ctx: Ctx, title: str, desc: str) -> str:
    slug = ctx.slug
    extra = {f"data_{k.replace('-', '_')}": v for k, v in ctx.svg_attrs.items()}
    head = svg.el("title", svg.esc(title), id=f"{slug}-title") + svg.el("desc", svg.esc(desc), id=f"{slug}-desc")
    body = [
        head,
        svg.el("rect", width="100%", height="100%", fill=ctx.c("paper")),
        svg.g(ctx.parts, class_="marks"),
        svg.g(ctx.overlay, class_="labels") if ctx.overlay else "",
        svg.g(_callouts(ctx), class_="callouts") if ctx.spec.get("annotations") else "",
        svg.g(_legend(ctx), class_="legend") if ctx.legend_items else "",
        _source(ctx),
    ]
    return svg.el(
        "svg", body, viewBox=f"0 0 {ctx.W} {ctx.H}", xmlns="http://www.w3.org/2000/svg", role="img",
        aria_labelledby=f"{slug}-title {slug}-desc", data_chart_type=ctx.meta["slug"],
        style=f"min-width:{ctx.W}px", **extra)
