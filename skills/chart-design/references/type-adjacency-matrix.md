# Adjacency matrix

**Best for:** dense networks (15–80 nodes) where a node-link drawing would be a hairball: team communication, co-occurrence, trade between regions. Sorted by group, communities appear as blocks.

**Decision-tree route:** RELATIONAL → network → *Network* (as a matrix when dense); structurally a *Heatmap* of node × node.
**Encoding:** position (row × column) for the pair; color lightness (rank 7) on a classed `seq` ramp for the weight, with the value printed in cells that fit it.
**Example:** [`assets/example-adjacency-matrix.html`](../assets/example-adjacency-matrix.html) · [dark](../assets/example-adjacency-matrix-dark.html) · [full](../assets/example-adjacency-matrix-full.html)

## Spec

```json
{
  "type": "adjacency-matrix",
  "title": "Reporting sells alongside every other module; Payments is mostly bought on its own",
  "source": "Illustrative data",
  "data": {
    "nodes": [{"id": "Reporting", "group": "Core modules"}, {"id": "Workflows", "group": "Core modules"}],
    "links": [{"source": "Reporting", "target": "Workflows", "value": 1040}]
  },
  "format": "int",
  "focus": ["Reporting"],
  "options": {"key_title": "Customers owning both"}
}
```

Graph data as in [network](type-network.md). Undirected by default (the matrix is symmetric).

| Field | Type | Meaning |
|---|---|---|
| `nodes[].id` / `.label` | text | Row and column key / displayed name |
| `nodes[].group` | text | Sort key; groups get an outlined block on the diagonal and a colored bracket label |
| `links[].value` | numeric ≥ 0 | Cell shade and printed value |

| Option | Default | Effect |
|---|---|---|
| `directed` | `false` | `true`: row = source, column = target, no mirroring |
| `order` | `"group"` | `"group"` (then by total weight), `"strength"`, or `"data"` |
| `classes`, `breaks` | `5`, auto | Ramp classes |
| `values` | `true` | Print values in cells ≥ 24px |
| `key_title` | `units` | Ramp key title |
| `callout_width` | `200` | Right gutter reserved when annotations exist |

**Anchors:** each node by id and label (right end of its row); each cell as `"ROW → COLUMN"`.

## Layout conventions

- Square cells; row labels left, column labels at the top at −45°; `rule` grid lines, `paper-2` diagonal, blank cells for no link.
- Group blocks outlined in `ink` on the diagonal; group brackets (series color) and mono caps names on the right. No legend.
- Focal node: its row and column outlined in `accent`, labels in `accent`.
- Classed ramp key in the top-right corner.

## Anti-patterns

- Alphabetical order: it hides every community. Sort by group or by a clustering.
- A continuous ramp with no key, or a rainbow ramp.
- Using it to trace paths through several nodes; that's what a [network graph](type-network.md) is for.

## Switch to

- Sparse graph, structure is the message → [network graph](type-network.md).
- Few groups, flows in both directions → [chord](type-chord.md).
- Two categorical dimensions that aren't the same node set → [heatmap](type-heatmap.md).
