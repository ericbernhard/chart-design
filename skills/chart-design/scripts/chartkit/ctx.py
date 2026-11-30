"""Render context: the one object every chart type draws through.

A type's `render(ctx)` reads `ctx.data` / `ctx.enc` / `ctx.opt`, lays out a
plot rectangle with `ctx.plot_rect(...)`, and appends SVG strings with
`ctx.add(...)`. Colors come only from `ctx.c(role)` (never hex literals), so the
style guide stays the single source of truth.

Verification hooks (scripts/verify_marks.py reads these):
  - `ctx.len_attrs(value, scale_id, axis)` on rects whose length encodes value
  - `ctx.area_attrs(value, scale_id)` on circles whose area encodes value
  - `ctx.angle_attrs(value, sweep_deg, group)` on wedges whose angle encodes value
"""
from __future__ import annotations

from dataclasses import dataclass

from . import color as colorlib
from . import fmt as fmtlib
from . import svg
from . import text as textlib

SIZE_PRESETS = {
    "doc-inline": (960, 540),
    "doc-wide": (1200, 600),
    "doc-tall": (960, 720),
    "slide-16x9": (1280, 720),
    "social-og": (1200, 630),
    "social-square": (1080, 1080),
    "square": (760, 760),
    "panel": (600, 360),        # one dashboard column (render_dashboard.py)
    "panel-wide": (1240, 400),  # a panel spanning both dashboard columns
}

FONT_TICK = 11
FONT_LABEL = 12
FONT_VALUE = 11
FONT_AXIS_TITLE = 10
FONT_CALLOUT = 15
FONT_SOURCE = 10
SOURCE_BAND = 30   # height reserved at the bottom for the source line
LEGEND_BAND = 30   # height reserved above the source line when a legend exists


class SpecError(ValueError):
    """The chart spec is missing or misusing a field; message says which and how to fix."""


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float

    @property
    def x1(self) -> float:
        return self.x + self.w

    @property
    def y1(self) -> float:
        return self.y + self.h

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    @property
    def cy(self) -> float:
        return self.y + self.h / 2


class Ctx:
    def __init__(self, spec: dict, theme, size: tuple[int, int], slug: str, meta: dict):
        self.spec = spec
        self.theme = theme
        self.W, self.H = size
        self.slug = slug
        self.meta = meta
        self.data = spec.get("data", [])
        self.enc = spec.get("encoding", {})
        self.opt = spec.get("options", {})
        self.focus = [str(f) for f in spec.get("focus", [])]
        self.parts: list[str] = []
        self.overlay: list[str] = []
        self.anchors: dict[str, tuple[float, float]] = {}
        self.legend_items: list[tuple[str, str, str]] = []
        self.svg_attrs: dict[str, str] = {}
        self._uid = 0
        if len(self.focus) > 2 and not meta.get("focus_any"):
            raise SpecError(f"`focus` lists {len(self.focus)} items; the accent marks 1-2 at most (style guide, focal rule)")

    # ---------- tokens ----------
    def c(self, role: str) -> str:
        return self.theme.c(role)

    def alpha(self, role: str, a: float) -> str:
        return colorlib.with_alpha(self.c(role), a)

    def series(self, i: int) -> str:
        return self.theme.series_color(i)

    def group_color(self, i: int, alpha: float = 1.0) -> str:
        """Series color i for a group: the full palette without a focus; beside a focus, the
        palette minus the accent's hue family (context_series)."""
        base = self.context_series(i) if self.focus else self.series(i)
        return colorlib.with_alpha(base, alpha) if alpha < 1 else base

    def context_series(self, i: int) -> str:
        """Palette colors for parts beside a focal (accent) part: skips any series color in the
        accent's hue family, so the focus stays the only thing in that hue."""
        pal = [c for c in self.theme.series if not colorlib.same_hue(c, self.c("accent"))] or list(self.theme.series)
        return pal[i % len(pal)]

    def ramp(self, role: str = "seq") -> list[str]:
        return self.theme.ramp(role)

    def seq(self, t: float, role: str = "seq") -> str:
        return colorlib.interpolate(self.ramp(role), t)

    def div(self, t: float) -> str:
        """t in -1..1, 0 = neutral midpoint."""
        return colorlib.interpolate(self.ramp("div"), (t + 1) / 2)

    def text_on(self, fill: str) -> str:
        return colorlib.text_on(fill, self.c("ink"), self.c("paper"), self.c("paper"))

    def is_focus(self, key) -> bool:
        return str(key) in self.focus

    def mark(self, key, default_role: str = "muted") -> str:
        return self.c("accent") if self.is_focus(key) else self.c(default_role)

    # ---------- data access ----------
    def field(self, channel: str, required: bool = True, default=None):
        name = self.enc.get(channel, default)
        if required and name is None:
            raise SpecError(f"{self.meta['slug']}: `encoding.{channel}` is required (name a data column)")
        if name is not None and self.data and isinstance(self.data, list) and isinstance(self.data[0], dict):
            if name not in self.data[0]:
                cols = ", ".join(self.data[0].keys())
                raise SpecError(f"{self.meta['slug']}: encoding.{channel} = {name!r} is not a column (have: {cols})")
        return name

    def values(self, channel: str, cast=float) -> list:
        name = self.field(channel)
        out = []
        for i, row in enumerate(self.data):
            v = row.get(name)
            try:
                out.append(cast(v) if cast and v is not None else v)
            except (TypeError, ValueError) as exc:
                raise SpecError(f"{self.meta['slug']}: row {i} column {name!r} = {v!r} is not numeric") from exc
        return out

    def unique(self, channel: str) -> list:
        name = self.field(channel)
        seen, out = set(), []
        for row in self.data:
            k = row.get(name)
            if k not in seen:
                seen.add(k)
                out.append(k)
        return out

    # ---------- formatting ----------
    def fmt(self, v, key: str = "format") -> str:
        return fmtlib.format_number(v, self.spec.get(key) or self.opt.get(key))

    def tick_fmt(self, step: float, key: str = "format"):
        return fmtlib.tick_formatter(self.spec.get(key) or self.opt.get(key), step)

    # ---------- layout ----------
    @property
    def has_legend(self) -> bool:
        return bool(self.legend_items)

    def bottom_reserved(self, legend: bool | None = None) -> float:
        legend = self.has_legend if legend is None else legend
        return SOURCE_BAND + (LEGEND_BAND if legend else 0)

    def plot_rect(self, left=56, right=32, top=28, bottom=40, legend: bool | None = None) -> Rect:
        """Plot area inside the SVG; `bottom` is the space for the x-axis, above legend + source bands."""
        reserved = self.bottom_reserved(legend)
        return Rect(left, top, self.W - left - right, self.H - top - bottom - reserved)

    def label_width(self, labels, size=FONT_LABEL, family="sans", weight=600) -> float:
        return max((textlib.width(str(s), size, family, weight) for s in labels), default=0)

    def uid(self, prefix: str = "u") -> str:
        self._uid += 1
        return f"{self.slug}-{prefix}{self._uid}"

    # ---------- drawing ----------
    def add(self, *parts: str) -> None:
        self.parts.extend(p for p in parts if p)

    def add_overlay(self, *parts: str) -> None:
        """Drawn after all marks (labels that must sit on top)."""
        self.overlay.extend(p for p in parts if p)

    def anchor(self, key, x: float, y: float) -> None:
        """Register a point an annotation can target by key."""
        self.anchors[str(key)] = (x, y)

    def legend(self, label: str, color: str, kind: str = "square") -> None:
        self.legend_items.append((str(label), color, kind))

    def label(self, x, y, s, size=FONT_LABEL, role="ink", anchor="start", weight=600, family="sans", **kw) -> str:
        return svg.text(x, y, s, fill=self.c(role) if not role.startswith(("#", "rgb")) else role,
                        font_size=size, font_family=self._family(family), font_weight=weight,
                        text_anchor=anchor if anchor != "start" else None, **kw)

    def mono(self, x, y, s, size=FONT_TICK, role="muted", anchor="start", weight=400, **kw) -> str:
        if "-" not in str(s):  # Inter's tabular figures also widen the ASCII hyphen; numbers use U+2212
            kw.setdefault("style", "font-variant-numeric:tabular-nums")
        return self.label(x, y, s, size=size, role=role, anchor=anchor, weight=weight, family="mono", **kw)

    def _family(self, family: str) -> str:
        return self.c({"sans": "font-sans", "mono": "font-mono", "serif": "font-title", "title": "font-title"}[family])

    def kind(self, family: str) -> str:
        """The width-estimate kind for a label family key ('sans', 'mono', 'title'/'serif')."""
        role = {"sans": "font-sans", "mono": "font-mono", "serif": "font-title", "title": "font-title"}[family]
        return self.theme.kind(role)

    # ---------- verification attrs ----------
    @staticmethod
    def len_attrs(value: float, scale_id: str, axis: str) -> dict:
        return {"data_v": f"{value:g}", "data_enc": f"len-{axis}", "data_scale": scale_id}

    @staticmethod
    def area_attrs(value: float, scale_id: str) -> dict:
        return {"data_v": f"{value:g}", "data_enc": "area", "data_scale": scale_id}

    @staticmethod
    def angle_attrs(value: float, sweep_deg: float, group: str) -> dict:
        return {"data_v": f"{value:g}", "data_enc": "angle", "data_sweep": f"{sweep_deg:.4f}", "data_scale": group}
