# Correlogram

**Best for:** screening which of 4–12 numeric variables move together, before choosing the pairs worth a scatter plot: account-health signals across customers, campaign metrics across channels.

**Decision-tree route:** NUMERIC → more than three numeric variables, not ordered → *Correlogram*.
**Encoding:** color hue and saturation on the diverging `div` ramp centered on r = 0 (a true midpoint), with Pearson's r printed in every cell.
**Example:** [`assets/example-correlogram.html`](../assets/example-correlogram.html) · [dark](../assets/example-correlogram-dark.html) · [full](../assets/example-correlogram-full.html)

## Spec

```json
{
  "type": "correlogram",
  "title": "Seat usage tracks net retention far more closely than NPS does",
  "source": "Illustrative data",
  "data": [{"account": "Acct 1000", "Logins per user": 1.3, "Seats used": 46, "Support tickets": 0, "NPS response": 8, "Net retention": 0}, {"account": "Acct 1007", "Logins per user": 3.3, "Seats used": 66, "Support tickets": 1, "NPS response": 9, "Net retention": 106}],
  "encoding": {"label": "account", "columns": ["Seats used", "Logins per user", "Support tickets", "NPS response", "Net retention"]},
  "focus": ["Seats used|Net retention"],
  "options": {"order": "none"}
}
```

Data is wide: one row per observation (at least 5; 30+ for stable r), one column per variable.

| Channel | Column type | Meaning |
|---|---|---|
| `columns` | list of 3–14 numeric columns | The variables; default is every numeric column |
| `label` | any, optional | Row identifier, excluded from the variables |

| Option | Default | Effect |
|---|---|---|
| `order` | `"cluster"` | `"cluster"` orders variables by average-linkage clustering on 1 − abs(r), so related ones sit together; `"none"` keeps `columns` order |

`focus` takes a variable name (its label turns `accent`) or `"A|B"` for one pair (an `accent` ring around that cell).

**Anchors:** each variable name (end of its diagonal label) and `A|B` / `B|A` above each cell's value.

## Layout conventions

- Lower triangle only (the matrix is symmetric). Each variable's name sits on the diagonal, so it labels both its row (to its left) and its column (below it).
- Cells print r to two decimals in mono 11px, `ink` or `paper` by contrast; tooltips carry r to four decimals and n.
- A stepped nine-swatch key from −1 to +1 sits under the triangle.
- Put n in `note`; correlations from few rows are noise.

## Anti-patterns

- A sequential ramp: it hides the sign of r.
- The full square matrix, which shows every value twice.
- Reading a strong r as cause, or as a straight-line fit without looking at the scatter.
- Mixing in ordinal codes or IDs as if they were measurements.

## Switch to

- One pair is the story → [scatter](type-scatter.md).
- Observations, not variables, are the subject → [PCA biplot](type-pca.md) or [parallel coordinates](type-parallel-coordinates.md).
- Hierarchy of how variables group → [dendrogram](type-dendrogram.md).
- Values across two categoric dimensions → [heatmap](type-heatmap.md).
