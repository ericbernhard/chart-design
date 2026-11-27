# Sparkline table

**Best for:** a table of KPIs where each metric's recent trend matters next to its current value, but exact history does not: an operating review, a dashboard header.

**Decision-tree route:** TIME SERIES → one variable per row → *Line chart* at word size; decision-tree §4 *Sparklines* (Tufte's datawords).
**Encoding:** position on each row's own scale (shape only); the printed values carry magnitude.
**Example:** [`assets/example-sparkline.html`](../assets/example-sparkline.html) · [dark](../assets/example-sparkline-dark.html) · [full](../assets/example-sparkline-full.html)

## Spec

```json
{
  "type": "sparkline",
  "title": "Logo churn is the one KPI that got worse all year",
  "source": "Illustrative data",
  "data": [{"month": "2025-07", "metric": "Logo churn", "value": 0.011},
           {"month": "2025-08", "metric": "Logo churn", "value": 0.012}],
  "encoding": {"x": "month", "y": "value", "series": "metric"},
  "focus": ["Logo churn"],
  "options": {"formats": {"Logo churn": {"kind": "pct", "precision": 1}}}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date | Time, oldest left |
| `y` | numeric (null = gap) | Value |
| `series` | categoric | One table row per metric, in data order |

| Option | Default | Effect |
|---|---|---|
| `formats` | spec `format` | Map of metric → number format for its latest value, change and tooltips |
| `change` | `"auto"` | `auto`: percentage-point change for `pct` metrics, relative % change otherwise; `pct` forces relative %; `abs` prints the absolute difference |
| `period_label` | first → last date | Header over the sparkline column (e.g. "Last 12 months") |
| `spark_width` | `480` | Maximum sparkline width in px (shrinks to fit) |

**Anchors:** each metric name (its latest point) and `<metric>:<date>`.

## Layout conventions

- Columns: metric name (sans), sparkline, latest value (mono, right-aligned), change over the period (mono). Mono uppercase headers over a `rule-solid` line; `rule` lines between rows.
- Each sparkline is scaled to its own min and max; the subtitle should say so. `data-baseline-zero="false"`.
- Lines `muted` 1.25px with an `ink` dot on the latest value; the focal row (name, line, dot, values) in `accent`.
- Missing values break the line; nothing is interpolated.
- No axes, gridlines or callout clutter inside a row (Tufte: data-intense, design-simple).

## Anti-patterns

- Comparing sparkline heights across rows: each has its own scale.
- Accenting every latest dot (the focal rule allows one or two rows).
- Adding axes, ticks or fills to each spark; it stops being word-sized.
- Hiding the current value; the spark is context for the number, not a replacement.

## Switch to

- Trends must be compared on one scale → [small multiples](type-small-multiples.md).
- One headline metric → [line](type-line.md).
- Progress against targets → [bullet](type-bullet.md).
