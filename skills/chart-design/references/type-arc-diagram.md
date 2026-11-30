# Arc diagram

**Best for:** a small network (≤ ~25 nodes) where the order of nodes means something (groups, a sequence, a pipeline) and you want every label readable: service calls, co-appearances, handoffs.

**Decision-tree route:** RELATIONAL → no value → *Arc diagram*.
**Encoding:** position of nodes on one line; arcs for links, width growing with weight (coarse); node **area** ∝ total weight (checked by `verify_marks.py`).
**Example:** [`assets/example-arc-diagram.html`](../assets/example-arc-diagram.html) · [dark](../assets/example-arc-diagram-dark.html) · [full](../assets/example-arc-diagram-full.html)

## Spec

```json
{
  "type": "arc-diagram",
  "title": "One in four new customers goes from onboarding straight to Support, with no CSM",
  "source": "Illustrative data",
  "data": {
    "nodes": [{"id": "AE SMB", "label": "AE SMB", "group": "Sales"}, {"id": "Onboarding", "label": "Onboarding", "group": "Customer success"}],
    "links": [{"source": "AE SMB", "target": "Onboarding", "value": 25}]
  },
  "format": "int",
  "focus": ["Onboarding"],
  "options": {"order": "data"}
}
```

Graph data as in [network](type-network.md): `{"nodes": [...], "links": [...]}` or link rows with `encoding.source/target/value`. More than 40 nodes is a spec error.

| Field | Type | Meaning |
|---|---|---|
| `nodes[].id` / `.label` | text | Key / displayed name |
| `nodes[].group` | text | Keeps the group contiguous on the line; series color and a bracket label |
| `links[].value` | numeric ≥ 0 | Arc width (0.75 + 4.25 × value / max) |

| Option | Default | Effect |
|---|---|---|
| `order` | `"group"` | `"group"` (groups contiguous, heaviest first within), `"strength"`, or `"data"` |
| `max_radius` | `9` | Radius of the heaviest node; others by √ |

**Anchors:** each node by `id` and `label` (just above its dot).

## Layout conventions

- Nodes evenly spaced on a `rule-solid` baseline; arcs above it, flattened only if the longest wouldn't fit.
- Arcs `muted` at 0.4 opacity; arcs touching a focal node in `accent`, drawn last.
- Labels horizontal under each node (truncated to the node pitch); groups bracketed under the labels in their series color with a mono caps name. No legend.

## Anti-patterns

- Unordered nodes: the same graph looks random. Order by group, then weight, and say so.
- Reading arc height as strength (it is only distance along the line).
- Rotated labels from too many nodes; past ~25, switch charts.

## Switch to

- Larger or denser graphs → [adjacency matrix](type-adjacency-matrix.md).
- Community structure without a meaningful order → [network graph](type-network.md).
- Directed flows among a few groups → [chord](type-chord.md).
