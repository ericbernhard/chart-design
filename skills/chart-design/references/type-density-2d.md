# 2-D density plot

**Best for:** where a few hundred or more (x, y) observations concentrate, read as regions: "half of all deals sit inside this line", including separate clusters.

**Decision-tree route:** NUMERIC → two numeric variables, not ordered, many points → *2D Density*.
**Encoding:** position × position (rank 1) for the region; sequential color bands (rank 7) for how much of the data each encloses.
**Example:** [`assets/example-density-2d.html`](../assets/example-density-2d.html) · [dark](../assets/example-density-2d-dark.html) · [full](../assets/example-density-2d-full.html)

## Spec

```json
{
  "type": "density-2d",
  "title": "Most new leads fit our customer profile but have barely engaged",
  "source": "Illustrative data",
  "data": [{"fit_score": 77, "engagement_score": 18}, {"fit_score": 62, "engagement_score": 20}],
  "encoding": {"x": "fit_score", "y": "engagement_score"},
  "focus": ["peak"],
  "options": {"x_title": "Fit score", "y_title": "Engagement score", "x_format": "int", "y_format": "int", "show_points": true, "bw_adjust": 1.3}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | Horizontal position (≥30 rows; a few hundred is better) |
| `y` | numeric | Vertical position |

| Option | Default | Effect |
|---|---|---|
| `bw_adjust` | `1` | Multiplier on Silverman's bandwidth per axis (0.2–4); raise it when clusters look patchy |
| `cell` | `4` | Grid spacing in pixels for the density surface (2–12) |
| `show_points` | `false` | Overlay the raw points so the reader can check the surface |
| `key_title` | "Share of points inside" | Title of the band key |
| `x_title` / `y_title`, `x_format` / `y_format` | — | As in [scatter](type-scatter.md) |

`focus: ["peak"]` marks the densest point in `accent`.

**Anchors:** `"peak"`, and any `"x,y"` pair in data units (e.g. `"60,35"` for a callout in an empty gap).

## Layout conventions

- Bands are highest-density regions holding 90%, 75%, 50% and 25% of the observations (the level is the density at that quantile of the points), so each shade has a concrete meaning, printed in the key.
- Contours come from marching squares on a Gaussian-kernel grid, joined into closed rings and filled even-odd, lightest (90%) to darkest (25%), each outlined in a faint `ink` hairline.
- The surface is clipped to the plot; where it meets the axis floor (no negative contract values) it is cut, not extrapolated.

## Anti-patterns

- A surface from a few dozen points: the smoothing invents blobs.
- Unlabelled shading ("density") with no statement of what a band holds.
- A bandwidth so wide it bridges two real clusters; compare with `show_points`.
- Rainbow ramps; bands are ordered and take the sequential ramp.

## Switch to

- Exact counts per area → [hexbin](type-hexbin.md).
- Few points → [scatter](type-scatter.md).
- One variable → [density](type-density.md).
