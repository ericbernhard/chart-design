"""Stacked area chart: parts stacked into a total over time, on a zero baseline."""
from __future__ import annotations

from ._evo_stack import render_stack

META = {
    "slug": "stacked-area",
    "name": "Stacked area chart",
    "family": "evolution",
    "encoding": "position (total) + length (bands)",
    "best_for": "A total over time and the parts that make it up, when the total's trajectory is the message",
    "read": "The top edge is the total. Each band's thickness at a date is that part's value. Only the bottom band sits on the zero line, so read it and the total exactly; read the middle bands as rough shares.",
    "why": "Stacking shows the total and its composition in one view. The focal part goes at the bottom, on the common baseline, so its own trend reads as precisely as the total.",
    "watch": "Bands above the bottom one sit on a moving baseline, so their trends are hard to read. If each part's own trend matters more than the total, use a multi-line chart. The axis must start at zero.",
}


def render(ctx) -> None:
    render_stack(ctx, "zero")
