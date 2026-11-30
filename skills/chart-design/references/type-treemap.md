# Treemap

**Best for:** part-to-whole across a two-level hierarchy with many leaves: cloud spend by area and service, headcount by department and team, disk use by folder.

**Decision-tree route:** CATEGORIC → one categoric variable → *Treemap*; RELATIONAL → value for nodes → *Treemap*.
**Encoding:** area (rank 5) of nested rectangles, squarified; group by color and outline. `verify_marks.py` checks every leaf's w × h ∝ value.
**Example:** [`assets/example-treemap.html`](../assets/example-treemap.html) · [dark](../assets/example-treemap-dark.html) · [full](../assets/example-treemap-full.html)

## Spec

Rows with a level list (outermost first), or a nested object:

```json
{
  "type": "treemap",
  "title": "Analytics is a $6.1M product line, and two thirds of it comes from Enterprise",
  "source": "Illustrative data",
  "data": [{"segment": "Enterprise", "product": "Core platform", "arr": 9800000},
           {"segment": "Enterprise", "product": "Analytics", "arr": 4100000}],
  "encoding": {"levels": ["segment", "product"], "value": "arr"},
  "focus": ["Enterprise / Analytics"],
  "format": {"kind": "si", "prefix": "$", "precision": 1}
}
```

Nested form: `"data": {"name": "All", "children": [{"name": "Enterprise", "children": [{"name": "Analytics", "value": 4100000}]}]}`. Internal values are always the sum of their leaves.

| Channel | Column type | Meaning |
|---|---|---|
| `levels` | list of categoric columns | Hierarchy path, outermost first (2 levels read best; deeper levels nest) |
| `value` | numeric ≥ 0 | Leaf area. Negative values are a spec error |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | `"desc"` puts the biggest tiles top-left; `"asc"`, or `"none"` keeps data order |
| `color` | `"group"` (≤ 6 groups) | `"group"` colors leaves by top-level group with the series palette; `"muted"` greys everything except the focus |
| `root_label` | `"All"` | Name of the root when built from rows (shown in tooltips) |
| `callout_width` | `230` | Right gutter reserved when annotations exist |

**Anchors:** each leaf by name and by `"Group / Leaf"`, each group by name (tile centers). Annotations without `dx` start in the right gutter.

## Layout conventions

- Squarified layout (port of d3.treemapSquarify), no padding: gaps are paper strokes (1px between leaves, 3px around groups), so areas stay exact.
- Group label in mono caps with its share, inside the group's top-left tile; leaf name (wrapped to two lines, then truncated) and value inside each tile that fits them, colored by `text_on`. Tiles too small for a label carry it in the tooltip.
- With a focus, the other leaves fade to 62% of their group color and the focal leaf takes `accent`.

## Anti-patterns

- Comparing two distant tiles precisely: area is rank 5.
- Padding between nested tiles (it shrinks small tiles more than large ones and breaks proportionality).
- More than ~6 top-level groups in distinct colors; use `"color": "muted"` and a focus instead.
- A single level with a handful of parts: a sorted [bar chart](type-bar.md) is clearer.

## Switch to

- Exact ranking of leaves → [bar chart](type-bar.md) or [dot plot](type-dot-plot.md).
- Three or more levels → [icicle](type-icicle.md) (lengths) or [sunburst](type-sunburst.md).
- The tree structure itself is the message → [dendrogram](type-dendrogram.md).
