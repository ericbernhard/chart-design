"""Number formatting after d3-format (rules-framework §G).

A format spec is a dict or a short string:
  "int" | "si" | "pct" | "fixed1" | "fixed2" | "auto"
  {"kind": "si", "prefix": "$", "suffix": "", "precision": 1}
"""
from __future__ import annotations

import math

_SI = ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k"))


def _norm(spec) -> dict:
    if spec is None:
        return {"kind": "auto"}
    if isinstance(spec, str):
        return {"kind": spec}
    return dict(spec)


def format_number(v, spec=None) -> str:
    s = _norm(spec)
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    kind = s.get("kind", "auto")
    prefix, suffix = s.get("prefix", ""), s.get("suffix", "")
    prec = s.get("precision")
    neg = v < 0
    a = abs(v)
    if kind == "auto":
        kind = "si" if a >= 10_000 else ("int" if float(a).is_integer() else "fixed1")
    if kind == "int":
        body = f"{round(a):,}"
    elif kind == "si":
        p = 1 if prec is None else prec
        body = None
        for scale, sym in _SI:
            if a >= scale:
                val = a / scale
                body = f"{val:.{p}f}"
                if "." in body:  # trim trailing decimal zeros only; "10" must stay "10"
                    body = body.rstrip("0").rstrip(".")
                body += sym
                break
        if body is None:
            body = f"{a:,.{0 if float(a).is_integer() else p}f}"
    elif kind == "pct":
        p = 0 if prec is None else prec
        body = f"{a * 100:.{p}f}"
        suffix = suffix or "%"
    elif kind.startswith("fixed"):
        p = int(kind[5:] or (prec if prec is not None else 1))
        body = f"{a:,.{p}f}"
    else:
        raise ValueError(f"unknown number format {kind!r}")
    sign = "−" if neg and body.strip("0.,") else ""
    return f"{sign}{prefix}{body}{suffix}"


def tick_formatter(spec, step: float):
    """Format ticks at a precision that matches the tick step."""
    s = _norm(spec)
    if s.get("kind", "auto") == "auto" and s.get("precision") is None:
        if step >= 1_000:
            s["kind"] = "si"
        elif float(step).is_integer():
            s["kind"] = "int"
        else:
            decimals = max(0, -int(math.floor(math.log10(step)))) if step > 0 else 1
            s["kind"] = f"fixed{min(decimals, 3)}"
    return lambda v: format_number(v, s)
