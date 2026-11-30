# Small multiples

**Best for:** comparing the trend of six or more series (channels, regions, products) without the tangle of a multi-line chart.

**Decision-tree route:** TIME SERIES → several variables → *Multi-line chart*, split one panel per series (decision-tree §4: small multiples almost always win for 4+ sub-categories).
**Encoding:** position on repeated aligned scales (Cleveland rank 2: position on non-aligned but identical scales).
**Example:** [`assets/example-small-multiples.html`](../assets/example-small-multiples.html) · [dark](../assets/example-small-multiples-dark.html) · [full](../assets/example-small-multiples-full.html)

## Spec

```json
{
  "type": "small-multiples",
  "title": "International bookings more than doubled while the US regions grew 11%",
  "source": "Illustrative data",
  "data": [{"month": "2025-01", "region": "International", "booked": 29000},
           {"month": "2025-01", "region": "West", "booked": 171000}],
  "encoding": {"x": "month", "y": "booked", "series": "region"},
  "focus": ["International"],
  "format": {"kind": "si", "prefix": "$", "precision": 1}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric (null = gap) | Value |
| `series` | categoric | One panel per series, in data order |

| Option | Default | Effect |
|---|---|---|
| `columns` | auto (panels near 1.5:1) | Number of panel columns |
| `context` | `true` | Draw every other series as a faint `muted` 0.2 line behind each panel's own series |
| `zero` | `true` | `false` lets the shared floor rise; the chart then prints "axis floor ≠ 0" |

**Anchors:** each series name (its last point) and `<series>:<date>`.

## Layout conventions

- One y scale and one time range shared by every panel; the chart says "same y scale in every panel" at the top right.
- Y tick labels only on the left column, x tick labels only on each column's bottom panel; gridlines in every panel.
- Panel header: series name left, latest value right. The focal panel's line, name and value are `accent`; others `muted` 2px.
- Missing values break the line. Too many panels for the canvas is rejected with a hint to set `columns` or a larger `size`.

## Anti-patterns

- Independent y scales per panel: every series then looks equally volatile and panels can't be compared.
- One series dwarfing the rest so the others flatten: chart rates or an index (start = 100) instead.
- Ordering panels alphabetically when a meaningful order (size, region) exists; order the data rows.

## Switch to

- Two to five series that cross and interact → [multi-line](type-multi-line.md).
- Word-sized trend next to a value → [sparkline](type-sparkline.md).
- The total of the series → [stacked area](type-stacked-area.md).
