# Sankey diagram

**Best for:** how a quantity splits and recombines through ordered stages: trial funnels by channel and outcome, budgets from source to use, patient pathways.

**Decision-tree route:** RELATIONAL → value for edges → *Sankey*.
**Encoding:** width: node height and band width are both ∝ flow on one shared scale. `verify_marks.py` checks every node's height ∝ its throughput; band widths use the same scale (in `data-width`).
**Example:** [`assets/example-sankey.html`](../assets/example-sankey.html) · [dark](../assets/example-sankey-dark.html) · [full](../assets/example-sankey-full.html)

## Spec

```json
{
  "type": "sankey",
  "title": "Six in ten MQLs are turned away by sales, the biggest leak before a deal",
  "source": "Illustrative data",
  "data": {
    "nodes": [{"id": "mql", "label": "MQL"}, {"id": "rejected", "label": "Not accepted by sales"}],
    "links": [{"source": "mql", "target": "rejected", "value": 7224}]
  },
  "focus": ["mql → rejected"],
  "options": {"order": "data"}
}
```

Graph data as in [network](type-network.md), read as **directed** (flows run `source` → `target`). A cycle is a spec error.

| Field | Type | Meaning |
|---|---|---|
| `nodes[].id` / `.label` | text | Key / displayed name; data order is the tie-breaker for node order |
| `links[].value` | numeric ≥ 0 | Flow; band width |

| Option | Default | Effect |
|---|---|---|
| `order` | `"auto"` | `"auto"` reorders nodes in each stage by barycenter sweeps to cut crossings (deterministic); `"data"` keeps data order |
| `iterations` | `6` | Barycenter sweeps (left→right and back) |
| `node_gap` | `18` | Vertical gap between nodes in a stage |
| `callout_width` | `210` | Right gutter reserved when annotations exist |

**Anchors:** each node by id and label (node center); each flow as `"SOURCE → TARGET"` by id or by label (middle of the band). Annotations without `dx` start in the right gutter.

## Layout conventions

- Stages from the longest path; nodes with no outflow move to the last stage (justified).
- Node height = max(inflow, outflow) × one scale chosen so the fullest stage fits; bands leave and enter in the order of the node at their other end.
- Bands `muted` at 0.22 opacity; focal node or flow in `accent` at 0.55, drawn on top. Nodes 14px wide in `ink`.
- First-stage labels to the left of the nodes, the rest to the right; name over value, with a paper halo over bands.

## Anti-patterns

- More than 4–5 stages or ~30 nodes: crossings make paths impossible to follow.
- Flows that don't conserve (a node's in ≠ out) without saying where the difference went; add an explicit "dropped" node.
- Using it when only the final split matters: a [stacked bar](type-stacked-bar.md) is clearer.

## Switch to

- Flows among peers with no stage order → [chord](type-chord.md).
- Geography of the flows → [connection map](type-connection-map.md).
- A plain hierarchy that only splits → [icicle](type-icicle.md) or [treemap](type-treemap.md).
