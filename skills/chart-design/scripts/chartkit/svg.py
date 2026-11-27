"""Tiny SVG string builder. Every element is a plain string; no DOM."""
from __future__ import annotations

from html import escape


def esc(s) -> str:
    return escape(str(s), quote=True)


def num(v) -> str:
    """Compact coordinate formatting: 2 decimals max, no trailing zeros, no -0."""
    r = round(float(v), 2)
    if r == 0:
        return "0"
    s = f"{r:.2f}".rstrip("0").rstrip(".")
    return s


def _attr_name(k: str) -> str:
    if k in ("class_", "cls"):
        return "class"
    return k.rstrip("_").replace("__", ":").replace("_", "-")


def attrs(**kw) -> str:
    out = []
    for k, v in kw.items():
        if v is None or v is False:
            continue
        name = _attr_name(k)
        if v is True:
            out.append(name)
        elif isinstance(v, float):
            out.append(f'{name}="{num(v)}"')
        else:
            out.append(f'{name}="{esc(v)}"')
    return (" " + " ".join(out)) if out else ""


def el(tag: str, children: str | list | None = None, **kw) -> str:
    a = attrs(**kw)
    if children is None or children == "" or children == []:
        return f"<{tag}{a}/>"
    if isinstance(children, (list, tuple)):
        children = "".join(c for c in children if c)
    return f"<{tag}{a}>{children}</{tag}>"


def text(x, y, s, **kw) -> str:
    return el("text", esc(s), x=float(x), y=float(y), **kw)


def title(s) -> str:
    """Native tooltip: carries full-precision values (rule 13) without hiding facts."""
    return el("title", esc(s))


def g(children, **kw) -> str:
    return el("g", children, **kw)


def path_d(points, close: bool = False) -> str:
    if not points:
        return ""
    d = "M" + " L".join(f"{num(x)},{num(y)}" for x, y in points)
    return d + (" Z" if close else "")


def arc_path(cx, cy, r0, r1, a0, a1) -> str:
    """Annular sector; angles in radians, 0 = 12 o'clock, clockwise."""
    import math

    def pt(r, a):
        return cx + r * math.sin(a), cy - r * math.cos(a)

    large = 1 if (a1 - a0) > math.pi else 0
    x0, y0 = pt(r1, a0)
    x1, y1 = pt(r1, a1)
    if r0 <= 0:
        return (f"M{num(cx)},{num(cy)} L{num(x0)},{num(y0)} "
                f"A{num(r1)},{num(r1)} 0 {large} 1 {num(x1)},{num(y1)} Z")
    x2, y2 = pt(r0, a1)
    x3, y3 = pt(r0, a0)
    return (f"M{num(x0)},{num(y0)} A{num(r1)},{num(r1)} 0 {large} 1 {num(x1)},{num(y1)} "
            f"L{num(x2)},{num(y2)} A{num(r0)},{num(r0)} 0 {large} 0 {num(x3)},{num(y3)} Z")
