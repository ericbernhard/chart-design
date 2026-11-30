# Choropleth map

**Best for:** the geographic pattern of a **rate** across US states: customers per 10,000 businesses, win rate, inbound leads per 100k. "Where is it high?" is the message, not the exact rank.

**Decision-tree route:** MAP → geographic representation → *Choropleth*.
**Encoding:** color lightness on a classed sequential ramp (Cleveland rank 7, the least precise); regions keep their true shape.
**Example:** [`assets/example-choropleth.html`](../assets/example-choropleth.html) · [dark](../assets/example-choropleth-dark.html) · [full](../assets/example-choropleth-full.html)

## Spec

```json
{
  "type": "choropleth",
  "title": "We are most concentrated around our Denver home market",
  "source": "Illustrative data",
  "data": [{"state": "CO", "per_10k": 9.4}, {"state": "AK", "per_10k": 3.1}],
  "encoding": {"region": "state", "value": "per_10k"},
  "format": {"kind": "fixed1"},
  "focus": ["CO"],
  "options": {"normalized": true, "key_title": "Customers per 10,000 businesses", "breaks": [1, 2, 3, 4, 6, 8, 10], "align": "center"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `region` | state: USPS code (`"MS"`), full name (`"Mississippi"`) or FIPS (`"28"`) | One row per state; 50 states + DC. Unknown names are a spec error |
| `value` | numeric rate (null = no data) | Shade class. Must already be a rate; see `normalized` |

| Option | Default | Effect |
|---|---|---|
| `normalized` | — (**required** `true`) | Confirms the values are rates (per capita, per area, a share). Without it the renderer refuses the spec (rule 11) and tells you to divide by population or area first |
| `classes` | `5` | Number of classes when `breaks` isn't given (nice breaks over the data range) |
| `breaks` | auto | Explicit class edges, low → high, spanning the data, e.g. `[0.06, 0.09, 0.12, 0.15, 0.18, 0.21]` |
| `midpoint` | — | Switches to the diverging ramp centered here. Only for a true midpoint (zero change, a target, 50%) |
| `key_title` | `units` or the value column | Title over the ramp key |
| `align` | `"left"` with annotations, else `"center"` | Map position in the frame; left leaves the Atlantic free for a callout |

**Anchors:** every state by USPS code, name and FIPS (the state's area-weighted centroid).

## Layout conventions

- Sequential ramp `seq`, light = low, in classed steps (no gradients); the lowest class sits above the paper color so it never reads as "empty".
- States with no value get a hatch and a "no data" swatch in the key. Missing is never shaded as zero.
- Paper-colored 0.75px borders; Alaska and Hawaii in the usual us-atlas insets (Albers USA).
- Focal states: 2.25px `accent` outline plus code and value at the centroid. The fill keeps its data color.
- Ramp key below the map, right-aligned to it: mono break labels under the joints.
- Native tooltips give every state's exact value.

## Anti-patterns

- Raw counts on states. The map then shows population, not the phenomenon (rule 11); the renderer refuses `normalized` ≠ true.
- A diverging ramp without a real midpoint.
- Rainbow or multi-hue ramps for an ordered quantity.
- Reading exact rank off shades: color is the weakest encoding. Add a sorted [dot plot](type-dot-plot.md) or [bar chart](type-bar.md) when rank matters.

## Switch to

- Raw counts or totals at places → [bubble map](type-bubble-map.md) or [cartogram](type-cartogram.md).
- Small states (DC, RI, DE) matter as much as large ones → [hexbin map](type-hexbin-map.md).
- Exact comparison between states → [bar chart](type-bar.md) sorted by value.
