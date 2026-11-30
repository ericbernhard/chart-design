# Stacked bar chart

**Best for:** totals across categories plus what each total is made of, when the total is the headline: bookings by quarter split by type, tickets by month split by channel.

**Decision-tree route:** CATEGORIC → two categoric variables → *Stacked barplot*; CATEGORIC AND NUMERIC → several numeric + categoric → *Stacked barplot*.
**Encoding:** length. Totals and the baseline segment sit on a common zero baseline (Cleveland rank 3); upper segments float.
**Example:** [`assets/example-stacked-bar.html`](../assets/example-stacked-bar.html) · [dark](../assets/example-stacked-bar-dark.html) · [full](../assets/example-stacked-bar-full.html)

## Spec

```json
{
  "type": "stacked-bar",
  "title": "Expansion doubled in two years and is now a third of new ARR while net new held flat",
  "source": "Illustrative data",
  "data": [{"quarter": "Q3 2026", "type": "Expansion", "arr": 1240000},
           {"quarter": "Q3 2026", "type": "Net New", "arr": 2380000}],
  "encoding": {"x": "quarter", "series": "type", "y": "arr"},
  "focus": ["Expansion"],
  "format": {"kind": "si", "prefix": "$", "precision": 2},
  "options": {"sort": "none", "orientation": "horizontal"}
}
```

Data is long: one row per (category, part). Values must be ≥ 0.

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One bar per category |
| `series` | categoric (≤6) | One segment per part, same order in every bar |
| `y` | numeric, ≥ 0 | Segment length |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | Orders bars by total; `"none"` for ordinal categories such as quarters |
| `orientation` | vertical ≤5 bars, else horizontal | Horizontal for many bars or long labels |
| `value_title` | — | Value-axis title |
| `callout_space` | `0` | Pixels reserved on the right for annotations |

`focus` names one part: it turns `accent` and moves to the baseline so it compares as accurately as a plain bar.

**Anchors:** each category key (above its total), `category|part` at each segment, and (vertical) each part name at its direct label.

## Layout conventions

- Every segment is tagged `data-enc="len-*"` with its own value on one shared scale; the chart declares `data-baseline-zero="true"`.
- Totals printed at the end of each bar in mono 11px `ink`; segment values inside when they fit, colored by contrast.
- Parts are labelled directly: to the right of the last bar (vertical) or over the top bar (horizontal), nudged apart with leaders; legend only as a fallback.
- 1px `paper` lines between segments; the focal part sits on the baseline.

## Anti-patterns

- Comparing a middle segment across bars: its baseline moves. Use a grouped bar or small multiples.
- More than six parts, or many slivers.
- Negative values (rejected; use a [grouped bar](type-grouped-bar.md)).
- Stacking when the total means nothing (averages, rates).

## Switch to

- Shares matter more than totals → [percent stacked bar](type-percent-stacked-bar.md).
- Each part's comparison across categories matters → [grouped bar](type-grouped-bar.md) or [small multiples](type-small-multiples.md).
- Continuous time with many periods → [stacked area](type-stacked-area.md).
- Both group size and mix matter → [mosaic](type-mosaic.md).
