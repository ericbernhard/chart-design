# Area chart

**Best for:** one quantity over time where the amount (bookings to date, open backlog, customers live) is the message, not just the change.

**Decision-tree route:** TIME SERIES → one variable → *Area chart*; NUMERIC → two numeric, ordered → *Area plot*.
**Encoding:** position of the top edge (Cleveland rank 1) plus length from the zero baseline to the edge.
**Example:** [`assets/example-area.html`](../assets/example-area.html) · [dark](../assets/example-area-dark.html) · [full](../assets/example-area-full.html)

## Spec

```json
{
  "type": "area",
  "title": "Bookings reached $11.2M by November, 6% ahead of plan",
  "source": "Illustrative data",
  "data": [{"month": "2026-01", "booked": 560000},
           {"month": "2026-02", "booked": 1280000}],
  "encoding": {"x": "month", "y": "booked"},
  "format": {"kind": "si", "prefix": "$", "precision": 1},
  "options": {"series_label": "Booked, fiscal year to date", "value_title": "New ARR booked"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric (null = gap) | Value |

| Option | Default | Effect |
|---|---|---|
| `series_label` | — | Direct label at the series' end (replaces a legend) |
| `focal` | `true` | `false` draws the area in `series-1` at 0.22 instead of `accent` at 0.28 (use when it is context) |
| `value_title` | — | Value-axis title |
| `zero` | `true` | Fixed. `false` is rejected: a filled height is a length from zero |

**Anchors:** each date as written in the data.

## Layout conventions

- The value axis always starts at zero and the chart declares `data-baseline-zero="true"`; the fill runs down to the `rule-solid` zero line.
- Fill `accent` at 0.28 with a 2px full-strength top edge (style guide: Area).
- End label: series name (sans) above the last value (mono), both in the area's color, beside a dot on the last point.
- Missing values split the area into separate pieces and print "no data"; nothing is interpolated.
- `encoding.series` is rejected: one series per area chart.

## Anti-patterns

- A raised floor: cutting the axis cuts the fill and overstates change (lie factor > 1).
- Several overlapping translucent areas: they mix into colors that mean nothing.
- Using area for a rate or an index where "amount" has no meaning; a line says it better.
- Smoothed (spline) edges.

## Switch to

- Change, not amount, is the message, or the floor isn't zero → [line](type-line.md).
- The total is made of parts → [stacked area](type-stacked-area.md).
- Several series to compare → [multi-line](type-multi-line.md).
