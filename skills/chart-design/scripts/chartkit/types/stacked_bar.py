"""Stacked bar: each bar is a total split into parts; every segment's length encodes its value."""
from __future__ import annotations

from ._cat_stack import render_stack

META = {
    "slug": "stacked-bar",
    "name": "Stacked bar chart",
    "family": "part-to-whole",
    "encoding": "length (totals and the baseline segment on a common baseline; upper segments on floating baselines)",
    "best_for": "Showing totals across categories and what each total is made of, when the total is the headline",
    "read": "Each bar's full length is the category's total (printed at its end). Segments split that total into parts, in the same order and color in every bar.",
    "why": "It answers two questions at once: which category is biggest, and what it is made of. The focal series sits on the baseline so it compares as accurately as a plain bar.",
    "watch": "Only the baseline segment and the totals share a common baseline; middle segments float, so compare them with a grouped bar or small multiples. Keep to six parts or fewer.",
}


def render(ctx) -> None:
    render_stack(ctx, "stacked-bar", normalize=False)
