# Chord diagram

**Best for:** flows among a handful of groups (≤ 8) where both directions matter: customers switching plan tiers at renewal, accounts moving between owners, migration between regions.

**Decision-tree route:** RELATIONAL → no value → *Chord*.
**Encoding:** angle (rank 4): each group's arc sweep ∝ everything it sends plus receives; each ribbon is as wide as its flow at both ends. `verify_marks.py` checks group and ribbon sweeps ∝ value.
**Example:** [`assets/example-chord.html`](../assets/example-chord.html) · [dark](../assets/example-chord-dark.html) · [full](../assets/example-chord-full.html)

## Spec

```json
{
  "type": "chord",
  "title": "Growth to Pro is the busiest move at renewal, and almost no one leaves Enterprise",
  "source": "Illustrative data",
  "data": {
    "nodes": [{"id": "Growth", "label": "Growth"}, {"id": "Pro", "label": "Pro"}],
    "links": [{"source": "Growth", "target": "Pro", "value": 118}]
  },
  "format": "int",
  "focus": ["Growth → Pro"]
}
```

Graph data as in [network](type-network.md), read as **directed** (`source` sends to `target`). More than 12 groups is a spec error.

| Field | Type | Meaning |
|---|---|---|
| `nodes[].id` / `.label` | text | Group key / displayed name; node order sets the order around the ring |
| `links[].value` | numeric ≥ 0 | Flow from `source` to `target` |

| Option | Default | Effect |
|---|---|---|
| `pad_angle` | `0.035` | Gap between groups, radians |
| `callout_width` | `220` | Right gutter reserved when annotations exist |

**Anchors:** each group by id and label (outside its arc); each flow as `"SOURCE → TARGET"` (middle of the ribbon). Annotations without `dx` start in the right gutter.

## Layout conventions

- Directed layout (after d3.chordDirected): a group's arc holds one slot per partner (out, then in), ordered by the partner's position around the ring, so ribbons don't twist.
- Ribbons take the color of the group they leave (series palette ≤ 6) at 0.55 opacity. Focus a group or a single `"A → B"` flow: it turns `accent`, everything else fades to `muted`.
- Labels outside the ring: name (sans 12) and "out · in" totals (mono), anchored away from the circle.

## Anti-patterns

- More than ~8 groups: thin ribbons become noise.
- Reading ribbon widths or angles precisely; put exact values in the subtitle or tooltips.
- Symmetric data drawn as directed (or the reverse): say which in the subtitle.

## Switch to

- Exact values or many groups → [adjacency matrix](type-adjacency-matrix.md).
- Flows through ordered stages → [Sankey](type-sankey.md).
- Geography of the flows matters → [connection map](type-connection-map.md).
