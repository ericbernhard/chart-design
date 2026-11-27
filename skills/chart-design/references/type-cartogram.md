# Cartogram

**Best for:** one total per state (customers, people, dollars, votes) where land area would otherwise mislead: the circles put the weight where the quantity is while keeping a recognisable map.

**Decision-tree route:** MAP → geographic representation → *Cartogram*.
**Encoding:** Dorling cartogram: one circle per state, **area ∝ value** (rank 5), placed near the state's true centroid. Optional color channel for a second, rate-type variable.
**Example:** [`assets/example-cartogram.html`](../assets/example-cartogram.html) · [dark](../assets/example-cartogram-dark.html) · [full](../assets/example-cartogram-full.html)

## Spec

```json
{
  "type": "cartogram",
  "title": "California, Texas and Florida hold a third of all accounts",
  "source": "Illustrative data",
  "data": [{"state": "TX", "accounts": 524}, {"state": "WY", "accounts": 6}],
  "encoding": {"region": "state", "size": "accounts"},
  "focus": ["TX"]
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `region` | state: USPS code, full name or FIPS | One row per state (a repeated state is a spec error) |
| `size` | numeric ≥ 0 | Circle **area** |
| `color` | numeric (optional) | Shades circles on a classed `seq` ramp with a key; use a rate here |

| Option | Default | Effect |
|---|---|---|
| `fill` | `0.32` | Share of the map's footprint the circles cover in total; sets the area scale |
| `iterations` | `240` | Collision-relaxation passes (deterministic) |
| `key_corner` | `"top-left"` | Size-key corner: `top-left`, `top-right`, `bottom-left`, `bottom-right` |
| `key_title` | `units` or the size column | Size-key title |
| `classes`, `breaks`, `midpoint`, `color_title`, `color_format` | — | Color channel controls (as in the choropleth) |

**Anchors:** each state by code, name and FIPS (circle center after relaxation).

## Layout conventions

- Circles start at each state's area-weighted centroid, then a fixed number of relaxation passes push overlaps apart and pull each circle back toward home. Same spec, same file.
- Without a color channel: circles `muted` at 0.75, focal state `accent`. With one: classed ramp, focal state outlined in `accent`.
- Code and value inside circles that fit them (`text_on` per fill); small circles get the code only, tiny ones rely on the tooltip.
- Nested size key on the chart's own scale, values capped at 40% of the max so the key stays small.

## Anti-patterns

- Reading position as exact geography: neighbors drift to make room.
- Shading by the same total that sets the size (double encoding, and the color then shows population).
- Radius ∝ value; the renderer always sizes by area, and `verify_marks.py` checks it.

## Switch to

- The value is a rate → [choropleth](type-choropleth.md) or [hexbin map](type-hexbin-map.md).
- Values at cities, not states → [bubble map](type-bubble-map.md).
- Precise ranking → sorted [bar chart](type-bar.md).
