# Dendrogram

**Best for:** showing which items cluster together and how tightly (customer segments, similar products, cities by climate), or drawing a known tree where branch height has meaning.

**Decision-tree route:** NUMERIC → more than three numeric, not ordered → *Dendrogram*; RELATIONAL → value for nodes → *Dendrogram*.
**Encoding:** position: each merge sits at its distance on a linear axis that starts at zero at the leaves (rank 1).
**Example:** [`assets/example-dendrogram.html`](../assets/example-dendrogram.html) · [dark](../assets/example-dendrogram-dark.html) · [full](../assets/example-dendrogram-full.html)

## Spec

Rows of items with numeric features (clustered by the renderer), or a nested tree:

```json
{
  "type": "dendrogram",
  "title": "Enterprise account ENT-04 uses the product like a light SMB account",
  "source": "Illustrative data",
  "data": [{"account": "ENT-01", "seat_activation_pct": 84, "sessions_per_user_wk": 6.1, "integrations": 9, "reports_per_100_seats": 42, "api_calls_per_seat_k": 3.8},
           {"account": "ENT-02", "seat_activation_pct": 79, "sessions_per_user_wk": 5.6, "integrations": 8, "reports_per_100_seats": 38, "api_calls_per_seat_k": 3.1}],
  "encoding": {"label": "account", "features": ["seat_activation_pct", "sessions_per_user_wk", "integrations", "reports_per_100_seats", "api_calls_per_seat_k"]},
  "focus": ["ENT-04"],
  "format": "fixed1",
  "options": {"cut": 2.4}
}
```

Nested form: `{"name": "root", "height": 3, "children": [{"name": "a"}, {"height": 1, "children": [...]}]}`. Leaves need `name`; internal nodes may give `height` (merge distance). Without heights the tree is drawn as a cladogram (height = levels above the leaves).

| Channel | Column type | Meaning |
|---|---|---|
| `label` | text | Leaf name |
| `features` | list of numeric columns | Variables to cluster on (Euclidean distance, average linkage) |

| Option | Default | Effect |
|---|---|---|
| `standardize` | `true` | z-score each feature first, so the largest-unit column doesn't dominate |
| `cut` | — | Draws a dashed `link` line at this distance and colors the clusters below it (series palette when ≤ 6 clusters) |
| `value_title` | "Euclidean distance (standardized)" | Axis title |
| `callout_width` | `210` | Right gutter reserved when annotations exist |

**Anchors:** each leaf name (just right of its label). Annotations without `dx` start in the right gutter.

## Layout conventions

- Horizontal: leaves on the right at distance 0, root on the left; elbow connectors; distance axis along the bottom with vertical gridlines.
- Leaf labels (sans 12) right of a dot; the focal leaf's dot and label in `accent`.
- With a cut, each cluster's branches and dots take one series color; branches above the cut stay `muted`. The cut line is labelled with the cluster count.
- Merge points carry the exact distance in their tooltip.

## Anti-patterns

- Reading leaf adjacency as similarity: two neighbors can join only at the root. Read the join height.
- Clustering unscaled features (income in dollars next to age in years).
- More than ~50 leaves: labels collide. Cluster first, then show the cluster tree.

## Switch to

- Hierarchy with values to compare → [treemap](type-treemap.md) or [icicle](type-icicle.md).
- Pairwise similarity is the message → [adjacency matrix](type-adjacency-matrix.md) or [correlogram](type-correlogram.md).
- Two numeric dimensions explain most of it → [PCA](type-pca.md) or [scatter](type-scatter.md).
