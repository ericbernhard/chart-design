# Density plot

**Best for:** a smooth view of one numeric variable's shape, or two to four groups overlaid on one axis (before vs after, plan A vs plan B) where the shift in shape is the message.

**Decision-tree route:** NUMERIC → one numeric variable → *Density*; two numeric, not ordered, many points → *Density*.
**Encoding:** position on a common axis (Cleveland rank 1) for where values fall; curve height for relative frequency.
**Example:** [`assets/example-density.html`](../assets/example-density.html) · [dark](../assets/example-density-dark.html) · [full](../assets/example-density-full.html)

## Spec

```json
{
  "type": "density",
  "title": "After-hours tickets wait a median of nearly 10 hours for a first reply, against 1.2 in the day",
  "source": "Illustrative data",
  "data": [{"window": "Business hours", "hours": 1.03}, {"window": "After hours", "hours": 11.1}],
  "encoding": {"x": "hours", "group": "window"},
  "focus": ["After hours"],
  "options": {"domain": [0, null]}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | One row per observation |
| `group` | categoric (optional, ≤4) | One curve per group |

| Option | Default | Effect |
|---|---|---|
| `bandwidth` | Silverman's rule per group | Kernel bandwidth in data units (one value for every curve) |
| `bw_adjust` | `1` | Multiplier on the automatic bandwidth (0.1–5); lower shows more detail |
| `domain` | data range ± 2.5 bandwidths | `[min, max]`, either `null`: clips the curve where values are impossible (no negative durations) |
| `rug` | on for one group of ≤300 | Tick per observation along the baseline |
| `order` | first appearance | Group order |
| `series_label` | the column name | Label for a single, ungrouped curve |
| `x_title` / `y_title` | — / "Share of observations (density)" | Axis titles |

**Anchors:** each group name (its peak), `"<group> median"`, `"<group> p95"` (on the curve at the 95th percentile, for tail callouts).

## Layout conventions

- Every curve integrates to the same area, so curves compare shape and position. The density axis carries no tick numbers: its units (per unit of x) mean nothing to a reader.
- Focal group: `accent` 2.5px line over a 0.28 tint; the others `muted` over a light tint. With no focus and ≤4 groups, the series palette.
- Direct labels at each peak: the group name and its median, placed clear of every curve. No legend.
- Dashed median ticks from the baseline to each curve.

## Anti-patterns

- Five or more overlaid curves: they turn to mud.
- Letting the curve run into impossible values (below zero) without setting `domain`.
- Comparing curve heights as if they were counts: a group with half the observations draws the same area.
- Smoothing a dozen points into a confident-looking curve; show them with a [strip](type-strip.md).

## Switch to

- Exact counts per range matter → [histogram](type-histogram.md).
- Five or more groups → [ridgeline](type-ridgeline.md).
- Groups side by side with summary statistics → [violin](type-violin.md) or [box plot](type-box-plot.md).
- Two numeric variables at once → [2-D density](type-density-2d.md).
