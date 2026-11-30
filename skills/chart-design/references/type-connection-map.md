# Connection map

**Best for:** routes, shipments, referrals or migration between places, where the shape of the network on the map is the message: one hub, a few corridors, coast-to-coast lanes.

**Decision-tree route:** MAP → geographic representation → *Connection map*.
**Encoding:** great-circle routes between projected positions; line width grows linearly with value (coarse); dots mark places.
**Example:** [`assets/example-connection-map.html`](../assets/example-connection-map.html) · [dark](../assets/example-connection-map-dark.html) · [full](../assets/example-connection-map-full.html)

## Spec

Data is a node list with coordinates plus a link list:

```json
{
  "type": "connection-map",
  "title": "Denver makes more than half of all customer site visits, mostly by plane",
  "source": "Illustrative data",
  "data": {
    "nodes": [{"id": "DEN", "label": "Denver", "lon": -104.99, "lat": 39.74}, {"id": "SEA", "label": "Seattle", "lon": -122.33, "lat": 47.61}],
    "links": [{"source": "DEN", "target": "SEA", "value": 14}]
  },
  "focus": ["DEN"],
  "options": {"key_unit": "visits"}
}
```

| Field | Type | Meaning |
|---|---|---|
| `nodes[].id` | text | Key used by links, focus and annotations |
| `nodes[].label` | text | Direct label (defaults to `id`) |
| `nodes[].lon`, `.lat` | decimal degrees | Position (Albers USA, with Alaska and Hawaii insets) |
| `links[].source`, `.target` | node id | Route ends |
| `links[].value` | numeric ≥ 0 (default 1) | Line width (linear, max = `max_width`) and tooltip |

| Option | Default | Effect |
|---|---|---|
| `max_width` | `7` | Stroke width of the heaviest route; others scale linearly (floor 0.6px for visibility) |
| `bow` | `0.12` | Upward bow as a share of route length, so parallel corridors separate. `0` draws the plain great circle |
| `key_unit` | `units` | Text after the value in the width key |
| `align` | `"center"` | Map position |

**Anchors:** each node id and label (the dot), and each route as `"SOURCE → TARGET"` (its midpoint).

## Layout conventions

- Basemap in `paper-2`; routes `muted` at 0.45 opacity, round caps, heaviest drawn last.
- Focus a node to accent the node and every route touching it (a hub), or a single route by its `"A → B"` key.
- Place dots in `ink` with a paper ring; labels placed by priority (focus, then volume) and dropped rather than overlapped.
- One width key in the corner: the heaviest route's value at its true width.

## Anti-patterns

- Hairballs: past ~40 routes, aggregate to corridors or focus on one hub.
- Encoding direction with arrowheads on long curves; say direction in the subtitle or split by direction.
- Reading long routes as important: length is geography, not volume.

## Switch to

- Flows through stages rather than across space → [Sankey](type-sankey.md).
- Who-connects-to-whom without geography → [network graph](type-network.md) or [chord](type-chord.md).
- Amount at each place → [bubble map](type-bubble-map.md).
