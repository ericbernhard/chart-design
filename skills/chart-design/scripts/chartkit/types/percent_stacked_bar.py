"""Percent stacked bar: every bar is 100%; segments are each part's share of its category."""
from __future__ import annotations

from ._cat_stack import render_stack

META = {
    "slug": "percent-stacked-bar",
    "name": "Percent stacked bar chart",
    "family": "part-to-whole",
    "encoding": "length of each share on a 0-100% scale",
    "best_for": "Comparing the mix (shares) across categories when the totals differ or don't matter",
    "read": "Every bar is 100% of its category. Each segment's length is that part's share, printed inside it. The focal part sits on the left edge, so its share compares across bars on a common baseline.",
    "why": "Normalizing removes the size difference between categories, so the composition is the only thing left to compare.",
    "watch": "It hides the totals: a big share of a tiny category looks as important as a big share of a large one. State the totals (subtitle or tooltip), and use a stacked bar when size matters.",
}


def render(ctx) -> None:
    render_stack(ctx, "percent-stacked-bar", normalize=True)
