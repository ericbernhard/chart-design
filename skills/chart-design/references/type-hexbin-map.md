# Hexbin map

**Best for:** a state-level value where every state should count equally on the page: DC, Rhode Island and Delaware stay as visible as Texas, and each tile has room for its code and value.

**Decision-tree route:** MAP → geographic representation → *Hexbin map*.
**Encoding:** color lightness on equal-area hexagon tiles (rank 7), plus a printed value in each tile.
**Example:** [`assets/example-hexbin-map.html`](../assets/example-hexbin-map.html) · [dark](../assets/example-hexbin-map-dark.html) · [full](../assets/example-hexbin-map-full.html)

## Spec

```json
{
  "type": "hexbin-map",
  "title": "Texas now draws the most inbound leads per business, after the Q3 search push",
  "source": "Illustrative data",
  "data": [{"state": "TX", "leads_per_100k": 168}, {"state": "AK", "leads_per_100k": 77}],
  "encoding": {"region": "state", "value": "leads_per_100k"},
  "format": "int",
  "focus": ["TX"],
  "options": {"key_title": "Inbound leads per 100k businesses", "breaks": [50, 70, 85, 100, 130, 170]}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `region` | state: USPS code, full name or FIPS | One tile per state (51 incl. DC); states not in the data are hatched "no data" |
| `value` | numeric (null = no data) | Tile shade, and the value printed under the code |

| Option | Default | Effect |
|---|---|---|
| `classes` | `5` | Number of classes when `breaks` isn't given |
| `breaks` | auto | Explicit class edges spanning the data |
| `midpoint` | — | Diverging ramp centered here; true midpoints only |
| `values` | `true` | Print the value in each tile (when tiles are ≥ 22px in radius) |
| `key_title` | `units` or the value column | Title over the ramp key |
| `align` | `"center"` | `"left"` frees the right side for callouts |

**Anchors:** each state by USPS code, name and FIPS (tile center).

## Layout conventions

- Fixed 51-tile grid (pointy-top hexes, odd rows offset half a tile), Alaska top-left, Hawaii bottom-left, Maine top-right. The grid is defined once in `_geo.HEX_GRID`.
- Classed `seq` ramp; code (sans 12/600) and value (mono 10) in each tile, colored by `text_on` per tile.
- No-data tiles: hatch and a `rule-solid` outline, labelled "no data" in the tile and in the key.
- Focal tile: 2.5px `accent` outline.
- Tiles still encode a rate best; counts are acceptable here only because every tile has the same area, so say what the value is in the subtitle.

## Anti-patterns

- Expecting true adjacency: some neighbors (MI, NJ, the Mountain West) shift. Don't use it for questions about borders or distance.
- Unlabelled tiles: the code is the only way readers locate a state on an abstract grid.
- More than ~7 classes; readers can't tell adjacent shades apart.

## Switch to

- Real shapes and regional texture matter → [choropleth](type-choropleth.md) (rates only).
- Magnitude rather than a rate → [cartogram](type-cartogram.md).
- Precise ranking → [bar chart](type-bar.md) or [dot plot](type-dot-plot.md).
