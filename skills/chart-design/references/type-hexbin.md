# Hexbin plot

**Best for:** two numeric variables with too many points for a scatter (a few hundred to millions): where the mass of the data sits, and whether it forms one cloud or several.

**Decision-tree route:** NUMERIC → two numeric variables, not ordered, many points → *Hexbin*.
**Encoding:** position × position (rank 1) for the cell; sequential color (rank 7) for the count in it.
**Example:** [`assets/example-hexbin.html`](../assets/example-hexbin.html) · [dark](../assets/example-hexbin-dark.html) · [full](../assets/example-hexbin-full.html)

## Spec

```json
{
  "type": "hexbin",
  "title": "Most deals close under $20k within two months; deals over $60k take five",
  "source": "Illustrative data",
  "data": [{"days_to_close": 148.7, "acv_k": 73.5}, {"days_to_close": 47.3, "acv_k": 8.8}],
  "encoding": {"x": "days_to_close", "y": "acv_k"},
  "focus": ["peak"],
  "options": {"x_title": "Days to close", "y_title": "First-year contract value", "y_format": {"kind": "int", "prefix": "$", "suffix": "k"}, "radius": 12, "key_title": "Opportunities per cell"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | Horizontal position (≥20 rows) |
| `y` | numeric | Vertical position |

| Option | Default | Effect |
|---|---|---|
| `radius` | `12` | Hexagon radius in pixels (4–60): the bin size, an editorial choice |
| `show_points` | `false` | Overlay the raw points as tiny `ink` dots |
| `key_title` | "Points per cell" | Title of the color key |
| `x_title` / `y_title`, `x_format` / `y_format` | — | As in [scatter](type-scatter.md) |

`focus: ["peak"]` outlines the densest cell in `accent`.

**Anchors:** `"peak"` (densest cell), and any `"x,y"` pair in data units.

## Layout conventions

- Cells use the `seq` ramp from 18% (one point) to 100% (the maximum count), so a single point is still visible and low counts recede; empty space stays `paper`.
- A discrete swatch key (no gradient) sits right-aligned in the top margin with the 1 and max counts.
- Cells are clipped to the plot area; a hairline `paper` stroke separates neighbors.
- Tooltips give each cell's count and its center in data units.

## Anti-patterns

- Reading exact counts from color; that is what the tooltip is for.
- A diverging or rainbow ramp for counts (counts have no midpoint).
- Hexbin for a few dozen points: every cell holds one or two. Use a [scatter](type-scatter.md).
- Cells so large that two clusters merge into one.

## Switch to

- Under ~200 points → [scatter](type-scatter.md).
- Smooth regions with "share of points inside" contours → [2-D density](type-density-2d.md).
- Hexagons over a map → [hexbin map](type-hexbin-map.md).
- One of the variables alone → [histogram](type-histogram.md).
