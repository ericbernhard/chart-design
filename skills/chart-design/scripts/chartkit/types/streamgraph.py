"""Streamgraph: stacked bands flowing around a moving centre line (no zero baseline by design)."""
from __future__ import annotations

from ._evo_stack import render_stack

META = {
    "slug": "streamgraph",
    "name": "Streamgraph",
    "family": "evolution",
    "encoding": "length (band thickness)",
    "best_for": "The rise and fall of many categories over a long period, read as an overview of rhythm and turnover",
    "read": "Each band's thickness at a date is its value; the key at top left gives the scale. Vertical position means nothing: the centre line moves to keep the stream smooth.",
    "why": "A wandering baseline (Byron & Wattenberg's wiggle) minimises slope across bands, so the eye follows each band's swell and fade instead of the stack's edge. It trades precision for an overview of change in many parts.",
    "watch": "No zero baseline and no value axis, so exact values and totals can't be read. Use it for gestalt, never for comparison; for a precise read use a stacked area or small multiples.",
}


def render(ctx) -> None:
    render_stack(ctx, "wiggle")
