# Mosaic plot

**Best for:** how two categoric variables split one population when both the size of each group and its mix matter: deal outcome by segment, plan by region.

**Decision-tree route:** CATEGORIC → two categoric variables → *Percent stacked barplot*, extended so column width carries each group's size.
**Encoding:** area (Cleveland rank 5). Column width ∝ column total; tile height ∝ share within the column; so tile area ∝ count.
**Example:** [`assets/example-mosaic.html`](../assets/example-mosaic.html) · [dark](../assets/example-mosaic-dark.html) · [full](../assets/example-mosaic-full.html)

## Spec

```json
{
  "type": "mosaic",
  "title": "Nearly half of Enterprise deals end in no decision, more than are lost to a competitor",
  "source": "Illustrative data",
  "data": [{"segment": "Enterprise", "outcome": "Won", "deals": 36},
           {"segment": "Enterprise", "outcome": "Lost", "deals": 58},
           {"segment": "Enterprise", "outcome": "No decision", "deals": 86}],
  "encoding": {"x": "segment", "y": "outcome", "value": "deals"},
  "focus": ["No decision"],
  "format": "int"
}
```

Data is long: one row per (column category, row category) with a count. Counts must be ≥ 0.

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric (≤8) | Columns; width ∝ column total |
| `y` | categoric (≤6) | Tiles within each column, stacked bottom-up in data order |
| `value` | numeric, ≥ 0 | Count; tile area ∝ count |

| Option | Default | Effect |
|---|---|---|
| `sort_cols` | `"total"` | `"total"` orders columns largest first; `"none"` keeps data order |
| `callout_space` | `0` | Pixels reserved on the right for annotations |

`focus` names a row category (its tiles `accent`, the rest `muted`) or a column (its label `accent`). Without a focus, row categories take the series palette.

**Anchors:** each column key (under its label), each row key (at its direct label), and `column|row` at each tile's center.

## Layout conventions

- Every tile is a rect tagged `data-enc="area"` on one `count` scale; `verify_marks.py` checks w × h ∝ count. Gaps are a fixed budget per column so they don't distort area.
- Tiles print their share of the column (mono 11px, by contrast) when they fit.
- Column labels below: name, then `share of all · count` in mono 10px; the last column's label may run into the right margin rather than truncate.
- Row categories labelled directly to the right of the last column, nudged apart with leaders.

## Anti-patterns

- Reading tile sizes instead of the printed shares (area is a weak encoding).
- Too many categories: slivers can't hold labels.
- Using it when group sizes are equal or irrelevant: a [percent stacked bar](type-percent-stacked-bar.md) is simpler.
- Unequal gaps between tiles (breaks area ∝ count).

## Switch to

- Group sizes don't matter → [percent stacked bar](type-percent-stacked-bar.md).
- Totals are the headline → [stacked bar](type-stacked-bar.md).
- A value (not a count) for each pair → [heatmap](type-heatmap.md).
- Nested hierarchy rather than two crossed variables → [treemap](type-treemap.md).
