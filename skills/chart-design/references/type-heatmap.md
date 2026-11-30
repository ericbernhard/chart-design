# Heatmap

**Best for:** spotting blocks, stripes and single hot cells across two categoric dimensions: feature adoption by month, error rate by service and hour, score by team and metric.

**Decision-tree route:** CATEGORIC → two categoric variables → *Heatmap*; CATEGORIC AND NUMERIC → several numeric + categoric → *Heatmap*; NUMERIC → more than three, not ordered → *Heatmap*.
**Encoding:** color saturation (Cleveland rank 7), with the exact value printed in every cell to recover precision.
**Example:** [`assets/example-heatmap.html`](../assets/example-heatmap.html) · [dark](../assets/example-heatmap-dark.html) · [full](../assets/example-heatmap-full.html)

## Spec

```json
{
  "type": "heatmap",
  "title": "Customers who signed up after the April onboarding change stay active longer",
  "source": "Illustrative data",
  "data": [{"cohort": "Apr 2026", "month": "M1", "active": 96}, {"cohort": "Jan 2026", "month": "M1", "active": 93}],
  "encoding": {"x": "month", "y": "cohort", "value": "active"},
  "focus": ["Apr 2026"],
  "options": {"sort_rows": "none", "sort_cols": "none", "key_title": "% of accounts active", "callout_space": 220}
}
```

Data is long: one row per cell. A missing (row, column) pair is drawn as a dashed empty cell, never as zero.

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric or ordinal | Columns |
| `y` | categoric | Rows |
| `value` | numeric | Cell color and printed value |

| Option | Default | Effect |
|---|---|---|
| `sort_rows` | `"value"` | `"value"` (mean, high first), `"cluster"` (average-linkage on row profiles), or `"none"` (data order, only for ordinal keys) |
| `sort_cols` | `"value"` | Same choices for columns; use `"none"` for months, hours, weekdays |
| `domain` | data min–max | `[lo, hi]` for the sequential ramp |
| `midpoint` | — | A true midpoint (0 change, a target, 50%) switches to the diverging `div` ramp centered on it |
| `values` | `true` | `false` hides cell numbers (only when cells are too small; tooltips keep them) |
| `key_title` | — | Caption beside the stepped color key |
| `callout_space` | `0` | Pixels reserved on the right for annotations |

`focus` takes a row key, a column key, or `"row|column"`; it draws a 2.5px `accent` outline around it and colors its label.

**Anchors:** each row key (right edge of the grid), each column key (above its header), and `row|column` at the top of each cell.

## Layout conventions

- Sequential ramp `seq` (near-`paper` → strong) so low values recede in both skins; diverging `div` only with a declared `midpoint`.
- Every cell prints its value in mono 11px, colored `ink` or `paper` per cell by contrast (`ctx.text_on`). 1.5px `paper` gutters between cells.
- A stepped key (seven swatches, no gradient) sits under the grid's right edge with the domain's ends labelled.
- Column labels on top in sans 11px `muted`, row labels left in sans 12px 600.

## Anti-patterns

- Alphabetical rows or columns (decision-tree §4: "Sort rows and columns by value or by clustering — never alphabetically unless the order itself is the message").
- A diverging ramp without a true midpoint, or a rainbow ramp.
- Color only, no numbers, when readers need exact values.
- Filling missing cells with zero.

## Switch to

- Precise comparison of a few rows → [multi-line](type-multi-line.md) or [grouped bar](type-grouped-bar.md).
- Correlations between numeric variables → [correlogram](type-correlogram.md).
- Two categoric variables where group sizes matter → [mosaic](type-mosaic.md).
- Connections between entities → [adjacency matrix](type-adjacency-matrix.md).
