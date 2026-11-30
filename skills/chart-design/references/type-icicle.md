# Icicle chart

**Best for:** a hierarchy three or more levels deep where each node's share matters as well as the structure: a budget by category, line item and detail; cost by org, team and project.

**Decision-tree route:** RELATIONAL → value for nodes → *Sunburst* (the icicle is its rectangular form; prefer it when values must be compared).
**Encoding:** length (rank 3): every node's height on one shared value axis, children stacked exactly within their parent. `verify_marks.py` checks each bar's height ∝ value.
**Example:** [`assets/example-icicle.html`](../assets/example-icicle.html) · [dark](../assets/example-icicle-dark.html) · [full](../assets/example-icicle-full.html)

## Spec

```json
{
  "type": "icicle",
  "title": "Sales and marketing are 44% of operating cost; account executives alone are 17%",
  "source": "Illustrative data",
  "data": {"name": "Operating cost", "children": [
    {"name": "Sales", "children": [{"name": "Account executives", "value": 7900000}]},
    {"name": "Research and development", "children": [{"name": "Engineering", "value": 9600000}]}]},
  "focus": ["Sales / Account executives"],
  "format": {"kind": "si", "prefix": "$", "precision": 1}
}
```

Same data shapes as the [treemap](type-treemap.md): nested `{name, children, value}` or rows with `encoding.levels` + `encoding.value`.

| Channel | Column type | Meaning |
|---|---|---|
| `levels` (rows form) | list of categoric columns | Hierarchy path, outermost first |
| `value` | numeric ≥ 0 | Leaf value; parents are the sum of their children |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | Sibling order: `"desc"`, `"asc"`, `"none"` |
| `show_root` | `true` | First column is the whole (name, total, 100%) |
| `extend_leaves` | `true` | A leaf that ends above the deepest level stretches to the right edge |
| `callout_width` | `220` | Right gutter reserved when annotations exist |

**Anchors:** every node by name and by `"Parent / Name"` path (below the root). Annotations without `dx` start in the right gutter.

## Layout conventions

- Depth runs left to right in equal columns; value runs top to bottom on one linear scale from zero (`data-baseline-zero="true"`).
- Gaps are 1.5px paper strokes, never subtracted from heights.
- Top-level branches take the series palette (≤ 6), deeper levels lighten the same hue; the focal node and its descendants are `accent`.
- Name (wrapped to two lines) and "value · share" inside each bar tall enough to hold them; slivers keep the tooltip only.

## Anti-patterns

- More than ~5 levels: the columns get too narrow for names. Prune or aggregate the tail.
- Sorting alphabetically: the largest-first order is what lets readers compare.
- Coloring every node a different hue; color belongs to the top-level branch.

## Switch to

- Two levels and many leaves → [treemap](type-treemap.md).
- A radial overview where the top split is the headline → [sunburst](type-sunburst.md).
- Flows that split *and* merge → [Sankey](type-sankey.md).
