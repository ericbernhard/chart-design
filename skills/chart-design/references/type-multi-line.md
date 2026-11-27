# Multi-line chart

**Best for:** two to five series over the same period where each series' own trajectory, and where they cross, is the message: signups by channel, latency by region.

**Decision-tree route:** TIME SERIES → several variables → *Multi-line chart*; NUMERIC → three or more numeric, ordered → *Line plot*.
**Encoding:** position on a common scale (Cleveland rank 1); every line shares one y axis.
**Example:** [`assets/example-multi-line.html`](../assets/example-multi-line.html) · [dark](../assets/example-multi-line-dark.html) · [full](../assets/example-multi-line-full.html)

## Spec

```json
{
  "type": "multi-line",
  "title": "Mobile overtook desktop as the top signup channel in 2026",
  "source": "Illustrative data",
  "data": [{"month": "2025-01", "channel": "Mobile app", "signups": 1800},
           {"month": "2025-01", "channel": "Desktop web", "signups": 4200}],
  "encoding": {"x": "month", "y": "signups", "series": "channel"},
  "focus": ["Mobile app"]
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric (null = gap) | Value |
| `series` | categoric | One line per series; long format, one row per series per date |

| Option | Default | Effect |
|---|---|---|
| `zero` | `true` | `false` lets the floor rise above zero; the renderer prints "axis floor ≠ 0" under the axis |
| `value_title` | — | Value-axis title, left-aligned above the tick column |

**Anchors:** each series name (its last point), and `<series>:<date>` for any point.

## Layout conventions

- One shared y scale; ticks every nice step with `rule` gridlines.
- With `focus`: the focal series is `accent` 2.5px with vertex dots, the rest `muted` 1.75px. Without `focus` and ≤6 series: the series palette in data order.
- Every line is named at its right end with its last value (sans name + mono value). End labels are pushed apart vertically so they never overlap; a thin leader joins a moved label to its line.
- A missing value breaks that series' line; a date missing for every series prints "no data".
- Hidden hit-circles carry native tooltips with full-precision values on every point.

## Anti-patterns

- More than five lines with no focus (spaghetti). More than six without `focus` is rejected.
- A legend box instead of end labels.
- Dual y-axes for series on different units: use [small multiples](type-small-multiples.md).
- Interpolating across gaps, or smoothing that invents peaks.

## Switch to

- More than ~5 series, or the comparison is each series' shape → [small multiples](type-small-multiples.md).
- The total of the series is the message → [stacked area](type-stacked-area.md); the mix → [percent stacked area](type-percent-stacked-area.md).
- Only two time points → [slope](type-slope.md).
- One series → [line](type-line.md).
