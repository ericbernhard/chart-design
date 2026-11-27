"""Percent stacked area chart: each part's share of the total, over time."""
from __future__ import annotations

from ._evo_stack import render_stack

META = {
    "slug": "percent-stacked-area",
    "name": "Percent stacked area chart",
    "family": "evolution",
    "encoding": "position (share) + length (bands)",
    "best_for": "How the mix of a total shifts over time, when share matters more than size",
    "read": "Every date sums to 100%. Each band's thickness is that part's share of the total on that date; the end labels give the latest share.",
    "why": "Normalising to 100% removes the total's growth, so a shift in mix shows even when everything is growing. The bottom and top bands sit on fixed edges and read most precisely.",
    "watch": "The total is gone: a growing share can be a shrinking amount. Say what the total did in the subtitle, or pair with a stacked area. Middle bands are hard to read; put the focal part at the bottom.",
}


def render(ctx) -> None:
    render_stack(ctx, "expand")
