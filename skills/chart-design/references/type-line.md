# Line chart

**Best for:** one numeric series over continuous time (weekly actives, MRR, latency) where trend and rate of change are the message.

**Decision-tree route:** TIME SERIES → one variable → *Line chart*; NUMERIC → two numeric, ordered → *Line plot*.
**Encoding:** position on a common scale (Cleveland rank 1); slope carries rate of change.
**Example:** [`assets/example-line.html`](../assets/example-line.html) · [dark](../assets/example-line-dark.html) · [full](../assets/example-line-full.html)

## Spec

```json
{
  "type": "line",
  "title": "Net revenue retention climbed from 97% to 114% after tiered packaging",
  "source": "Illustrative data",
  "data": [{"month": "2024-11", "nrr": 1.046},
           {"month": "2024-12", "nrr": 1.041}],
  "encoding": {"x": "month", "y": "nrr"},
  "format": {"kind": "pct", "precision": 0},
  "options": {"series_label": "Net revenue retention"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric (null = gap) | Value; a `null` breaks the line and is marked "no data" |

| Option | Default | Effect |
|---|---|---|
| `zero` | `true` | `false` lets the floor rise above zero; the renderer then prints "axis floor ≠ 0" under the axis |
| `series_label` | — | Direct label at the line's end (replaces a legend) |
| `focal` | `true` | `false` draws the line in `muted` (use when it is context for another chart) |
| `value_title` | — | Value-axis title |

**Anchors:** each date as written in the data.

## Layout conventions

- Calendar-aware ticks: months, quarters or years, chosen to give ~6 labels; the first tick and every January carry the year.
- The line is `accent` 2.5px with small vertex dots that carry exact values as tooltips.
- End-of-line value label in `accent`; no legend for a single series.
- Missing values break the line. Never interpolate silently (rule 20).

## Anti-patterns

- Connecting across a gap in the data.
- Dual y-axes (two series on unrelated scales read as correlated). Use [small multiples](type-small-multiples.md).
- Smoothing (splines) that invents peaks between observations.
- A floor above zero without saying so.

## Switch to

- Several series → [multi-line](type-multi-line.md); more than ~5 → [small multiples](type-small-multiples.md).
- Volume or cumulative total is the message → [area](type-area.md).
- Only two time points → [slope](type-slope.md).
- Word-sized trend inside a table or sentence → [sparkline](type-sparkline.md).
