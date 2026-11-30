# Bubble map

**Best for:** counts or totals at real places (cities, sites, stores, warehouses) where both location and amount matter: customers by metro, open roles by office.

**Decision-tree route:** MAP → geographic representation → *Bubble map*.
**Encoding:** circle area at a projected position (rank 5 for the amount). Area ∝ value through `scales.Sqrt`; `verify_marks.py` re-measures every circle.
**Example:** [`assets/example-bubble-map.html`](../assets/example-bubble-map.html) · [dark](../assets/example-bubble-map-dark.html) · [full](../assets/example-bubble-map-full.html)

## Spec

```json
{
  "type": "bubble-map",
  "title": "Dallas passed Denver this year to become our largest metro",
  "source": "Illustrative data",
  "data": [{"metro": "Dallas", "lon": -96.8, "lat": 32.78, "customers": 91}, {"metro": "Denver", "lon": -104.99, "lat": 39.74, "customers": 87}],
  "encoding": {"label": "metro", "size": "customers", "lon": "lon", "lat": "lat"},
  "format": "int",
  "focus": ["Dallas"],
  "options": {"key_title": "Customers", "labels": 9}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `label` | text | Place name: direct label, tooltip, annotation key |
| `size` | numeric ≥ 0 | Circle **area** |
| `lon`, `lat` | decimal degrees (default column names `lon`, `lat`) | Position, projected with Albers USA (lower 48 + Alaska and Hawaii insets). Points outside the US map are a spec error |

| Option | Default | Effect |
|---|---|---|
| `max_radius` | 7.5% of the plot's short side | Radius of the largest value; every other circle scales by √value |
| `labels` | `8` | How many places get a direct label (largest first, focus always); a label is dropped rather than overlap |
| `key_title` | `units` or the size column | Title of the nested-circle size key |
| `align` | `"left"` | Map position; left keeps the bottom-right corner free for the key |

**Anchors:** each place's `label` (circle center).

## Layout conventions

- Quiet basemap: states in `paper-2` with 0.5px `rule-solid` borders, so circles carry the ink.
- Circles `muted` at 0.38 opacity with a 0.9px outline; drawn largest first so small ones stay on top. Focal place in `accent`.
- Size key: nested circles on the chart's own scale, bottom-right, with mono value labels.
- Direct labels: name (sans 12) over value (mono 11), placed right, left, above or below the circle, with a paper halo.

## Anti-patterns

- Radius ∝ value (area grows with the square; lie factor up to 2× and more). The renderer always uses √.
- Shading states by the same counts in addition to sizing circles.
- Dozens of overlapping circles in one metro area: aggregate, or zoom to a region.

## Switch to

- The values are rates over regions → [choropleth](type-choropleth.md).
- One total per state → [cartogram](type-cartogram.md).
- Flows between places → [connection map](type-connection-map.md).
- Location doesn't matter → [bar chart](type-bar.md).
