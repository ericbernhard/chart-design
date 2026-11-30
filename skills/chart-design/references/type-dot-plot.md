# Dot plot

**Best for:** comparing one value across many categories when zero is not a meaningful reference (scores, rates, ages), or showing two to three values per category (before/after, target/actual) where the gap is the story.

**Decision-tree route:** CATEGORIC AND NUMERIC → one numeric + one categoric → *Barplot / Lollipop*, filtered by the Cleveland hierarchy to position (decision-tree §4, "Bar vs dot plot": Robbins prefers dot plots when the zero baseline is uninformative).
**Encoding:** position along a common scale (Cleveland rank 1).
**Example:** [`assets/example-dot-plot.html`](../assets/example-dot-plot.html) · [dark](../assets/example-dot-plot-dark.html) · [full](../assets/example-dot-plot-full.html)

## Spec

```json
{
  "type": "dot-plot",
  "title": "Webinar leads got a third cheaper while paid social rose 28%",
  "source": "Illustrative data",
  "data": [{"channel": "Webinars", "year": "FY2025", "cpl": 140},
           {"channel": "Webinars", "year": "FY2026", "cpl": 95}],
  "encoding": {"x": "channel", "y": "cpl", "series": "year"},
  "focus": ["FY2026"],
  "format": {"kind": "int", "prefix": "$"},
  "options": {"zero": true}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One row per category |
| `y` | numeric | Horizontal position of the dot |
| `series` | categoric, optional (≤6) | Several dots per row, joined by a gap line; colored by series |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | `"desc"`, `"asc"`, or `"none"` (data order) |
| `sort_by` | last series | Which series orders the rows |
| `zero` | `false` | `true` forces the axis to include zero |
| `value_title` | — | Value-axis title |

`focus` names a category (single series) or a series (multi-series: that series in `accent`, the rest `muted`). Without a focus, series take the palette.

**Anchors:** each category key (past the row's highest value label) and `category|series` at each dot.

## Layout conventions

- Rows sorted by value; a dotted `rule` guide runs across each row so the eye can travel from label to dot.
- When the axis doesn't include zero, the renderer prints "axis floor ≠ 0" under it and declares `data-baseline-zero="false"`.
- With series: a `rule-solid` 2px line joins each row's lowest and highest dot; value labels sit outside the extremes; series names label the top row's dots directly (legend only if they would collide).
- Dots r=5, focal r=6, with a `paper` halo so overlapping dots stay distinct.

## Anti-patterns

- Bars for values where zero is meaningless (satisfaction 58 vs 77 drawn as bars hides the gap).
- More than three series per row: the dots collide. Use [small multiples](type-small-multiples.md).
- Unsorted rows for nominal categories.
- Connecting dots across rows with a line (implies a sequence that isn't there).

## Switch to

- Zero is meaningful and totals matter → [bar](type-bar.md) or [lollipop](type-lollipop.md).
- Two time points across few categories, where the direction of change is the message → [slope](type-slope.md).
- The full distribution per category, not one summary value → [strip](type-strip.md) or [box plot](type-box-plot.md).
