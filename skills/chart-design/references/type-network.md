# Network graph

**Best for:** who connects to whom when structure is the message: communities, the bridges between them, and hubs. Collaboration, referrals, dependencies, co-occurrence (up to ~60 nodes).

**Decision-tree route:** RELATIONAL → network → *Network*.
**Encoding:** position from a force layout (no metric meaning); node **area** ∝ total link weight (checked by `verify_marks.py`); line width grows with weight (coarse); color = group.
**Example:** [`assets/example-network.html`](../assets/example-network.html) · [dark](../assets/example-network-dark.html) · [full](../assets/example-network-full.html)

## Spec

```json
{
  "type": "network",
  "title": "One reseller sends over 40% of all partner referrals, into every region",
  "source": "Illustrative data",
  "data": {
    "nodes": [{"id": "West", "group": "Sales regions"}, {"id": "Reseller 2", "group": "Resellers"}],
    "links": [{"source": "Reseller 2", "target": "West", "value": 14}]
  },
  "format": "int",
  "focus": ["Reseller 2"]
}
```

Graph data, shared by the network, arc diagram, chord, adjacency matrix and Sankey: `{"nodes": [{id, label?, group?}], "links": [{source, target, value?}]}`, or plain link rows with `encoding: {"source", "target", "value"}` (nodes inferred). Links are undirected here; duplicates are summed.

| Field | Type | Meaning |
|---|---|---|
| `nodes[].id` | text | Key for links, focus and annotations |
| `nodes[].label` | text | Displayed name (defaults to `id`) |
| `nodes[].group` | text | Community: series color (≤ 6 groups) and a direct group label |
| `links[].value` | numeric ≥ 0 (default 1) | Link weight: line width, attraction in the layout, node size |

| Option | Default | Effect |
|---|---|---|
| `iterations` | `400` | Force-layout passes (fixed; same spec → same file) |
| `seed` | `7` | Seed for the starting positions (`stats.seeded`) |
| `max_radius` | `15` | Radius of the node with the largest total weight; others by √ |
| `labels` | `"all"` | Max node labels (focus first, then by weight); a label is dropped rather than overlap |

**Anchors:** each node by `id` and `label` (node center).

## Layout conventions

- Fruchterman–Reingold layout with a centering pull, seeded starting positions grouped by community, fixed iteration count.
- Edges `muted` at 0.35 opacity; edges touching a focal node in `accent`. Heavy and focal edges draw last.
- Group names in mono caps with a color dot, placed beside each group's extent (legend only if they can't fit).
- Node labels right, left, above or below the node, with a paper halo.

## Anti-patterns

- Reading distance or position as data. Only connections are data.
- Hairballs: past ~60 nodes or dense graphs, filter to a neighborhood or use an [adjacency matrix](type-adjacency-matrix.md).
- Random layouts that change on every render (this renderer is seeded and fixed).
- Coloring by more than six groups.

## Switch to

- Dense graph or exact weights → [adjacency matrix](type-adjacency-matrix.md).
- Small graph where order matters (groups, sequence) → [arc diagram](type-arc-diagram.md).
- Flows among a few groups → [chord](type-chord.md); flows through stages → [Sankey](type-sankey.md).
