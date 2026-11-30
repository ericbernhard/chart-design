# Scatter plot

**Best for:** whether two numeric variables move together (campaign spend and pipeline, price and churn), how strongly, and which observations break the pattern.

**Decision-tree route:** NUMERIC → two numeric variables, not ordered, few points → *Scatter plot*.
**Encoding:** position × position (Cleveland rank 1 on both axes).
**Example:** [`assets/example-scatter.html`](../assets/example-scatter.html) · [dark](../assets/example-scatter-dark.html) · [full](../assets/example-scatter-full.html)

## Spec

```json
{
  "type": "scatter",
  "title": "Pipeline rises with campaign spend, except at the two national trade shows",
  "source": "Illustrative data",
  "data": [{"campaign": "Trade show: National A", "spend_k": 118.0, "pipeline_k": 310}, {"campaign": "Webinar 01", "spend_k": 13.2, "pipeline_k": 192}],
  "encoding": {"x": "spend_k", "y": "pipeline_k", "label": "campaign"},
  "focus": ["Trade show: National A", "Trade show: National B"],
  "options": {"x_title": "Campaign spend", "y_title": "Pipeline created", "x_format": {"kind": "int", "prefix": "$", "suffix": "k"}, "y_format": {"kind": "int", "prefix": "$", "suffix": "k"}, "trend": true}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | Horizontal position |
| `y` | numeric | Vertical position |
| `label` | text (optional) | Names each point: tooltip, anchor, focus key |
| `group` | categoric (optional, ≤6) | Colors points by group with a dot legend (direct labels cannot follow interleaved clouds) |

| Option | Default | Effect |
|---|---|---|
| `trend` | `false` | Least-squares line in `link` dashed, labelled with Pearson's r |
| `label_points` | `[]` | Labels to print in `ink` where they fit without overlap (context, not focus) |
| `radius` | 4 (≤150 pts), 3 (≤600), 2 | Dot radius |
| `x_title` / `y_title` | — | Axis titles (the y title sits above the tick column) |
| `x_format` / `y_format` | `format` | Per-axis number formats (may sit at spec level or in `options`) |

**Anchors:** each point label, `"trend"` (right end of the fit), and any `"x,y"` pair in data units (e.g. `"12.5,0.8"`).

## Layout conventions

- Horizontal gridlines only, a `rule-solid` baseline; axes are position scales and need not include zero, but a non-negative variable is never padded below zero.
- Dots `muted` at 0.75 opacity with a `paper` halo; focal points `accent`, one size up, named in place.
- Labels are placed by a collision-aware placer (right, left, above, below, diagonals); context labels are skipped where they would collide, focal labels never are.
- Tooltips carry the label and both values.

## Anti-patterns

- Implying cause from a fit line. The annotation names a mechanism only when it is known.
- Hundreds of overplotted points: density is invisible. Use [hexbin](type-hexbin.md).
- Rainbow-colored points by an arbitrary id.
- Two y-axes, or connecting unordered points with a line.

## Switch to

- A third numeric variable as magnitude → [bubble](type-bubble.md).
- Hundreds of points → [hexbin](type-hexbin.md) or [2-D density](type-density-2d.md).
- The points are a time sequence → [connected scatter](type-connected-scatter.md).
- Many variables at once → [correlogram](type-correlogram.md) or [PCA](type-pca.md).
