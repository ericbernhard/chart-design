# Grouped bar chart

**Best for:** comparing two or three sub-groups side by side within each category: this year vs last by region, plan A vs plan B by criterion.

**Decision-tree route:** CATEGORIC → two categoric variables → *Grouped barplot*; CATEGORIC AND NUMERIC → several numeric + categoric → *Grouped barplot*.
**Encoding:** length on a common zero baseline (Cleveland rank 3), for every bar.
**Example:** [`assets/example-grouped-bar.html`](../assets/example-grouped-bar.html) · [dark](../assets/example-grouped-bar-dark.html) · [full](../assets/example-grouped-bar-full.html)

## Spec

```json
{
  "type": "grouped-bar",
  "title": "Every region grew new bookings this year, the West fastest",
  "source": "Illustrative data",
  "data": [{"region": "West", "year": "FY2025", "bookings": 610000}, {"region": "West", "year": "FY2026", "bookings": 1040000}],
  "encoding": {"x": "region", "series": "year", "y": "bookings"},
  "focus": ["FY2026"],
  "format": {"kind": "si", "prefix": "$", "precision": 2}
}
```

Data is long: one row per (category, series).

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One cluster per category |
| `series` | categoric (≤6; 2–3 is the sweet spot) | One bar per series inside each cluster, same order everywhere |
| `y` | numeric | Bar length from zero |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | Orders clusters by `sort_by`; `"none"` keeps data order |
| `sort_by` | focal series, else the last | Which series orders the clusters |
| `orientation` | vertical ≤6 clusters, else horizontal | Horizontal for many clusters or long labels |
| `value_title` | — | Value-axis title |

`focus` names a series: it turns `accent`; with two series the other is `muted`, with three or more the rest keep the palette.

**Anchors:** each category key (above its tallest bar) and `category|series` above each bar.

## Layout conventions

- Every bar rect is tagged `data-enc="len-y"` (or `len-x`) on one shared scale; the chart declares `data-baseline-zero="true"`.
- Value labels (mono 10px) on every bar when they fit the bar width; the focal series' labels in `accent`.
- Series names label the first cluster directly (above the bars when vertical, after the values when horizontal); a legend appears only if they don't fit.
- Clusters sorted by the focal series' value unless the categories are ordinal.

## Anti-patterns

- Four or more bars per cluster: the eye stops comparing (decision-tree §4). Use small multiples.
- A truncated value axis.
- Different series order or colors from cluster to cluster.
- Using it when the total per category is the message.

## Switch to

- The total per category is the headline → [stacked bar](type-stacked-bar.md).
- Shares, not amounts → [percent stacked bar](type-percent-stacked-bar.md).
- Two values per category where the change is the story → [dot plot](type-dot-plot.md) or [slope](type-slope.md).
- Four or more series → [small multiples](type-small-multiples.md).
