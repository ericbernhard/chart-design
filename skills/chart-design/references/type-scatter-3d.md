# 3-D scatter plot

**Best for:** rarely: three numeric variables whose joint shape is the point (an interaction, where the outcome is high only when both inputs are), for a technical audience.

**Decision-tree route:** NUMERIC → three numeric variables, not ordered → *3d Scatter or Surface*.
**Encoding:** position × position × projected depth; depth is the weakest of the three because a static page loses it.
**Example:** [`assets/example-scatter-3d.html`](../assets/example-scatter-3d.html) · [dark](../assets/example-scatter-3d-dark.html) · [full](../assets/example-scatter-3d-full.html)

## Spec

```json
{
  "type": "scatter-3d",
  "title": "Discounts above 20% appear only on deals that are both large and slow",
  "source": "Illustrative data",
  "data": [{"deal": "Opp 4290", "acv_k": 92.0, "cycle_days": 188, "discount": 0.29}, {"deal": "Opp 3100", "acv_k": 26.2, "cycle_days": 193, "discount": 0.106}],
  "encoding": {"x": "acv_k", "y": "cycle_days", "z": "discount", "label": "deal"},
  "focus": ["Opp 4290", "Opp 4307"],
  "options": {"x_title": "Contract value", "y_title": "Days to close", "z_title": "Discount", "x_format": {"kind": "int", "prefix": "$", "suffix": "k"}, "z_format": {"kind": "pct", "precision": 0}}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | Across the front edge of the floor |
| `y` | numeric | Depth: recedes up and to the right |
| `z` | numeric | Height above the floor |
| `label` | text (optional) | Names each point: tooltip, anchor, focus key |

| Option | Default | Effect |
|---|---|---|
| `angle` | `30` | Angle of the receding axis in degrees (15–60) |
| `depth` | `0.55` | Receding axis length as a share of the front width (0.3–1; cabinet projection uses ~0.5) |
| `x_title` / `y_title` / `z_title` | column names | Axis titles |
| `x_format` / `y_format` / `z_format` | `format` | Per-axis number formats |

Default size is `doc-tall` (960×720). At most 200 points.

**Anchors:** each point label.

## Layout conventions

- Static oblique (cabinet) projection: the front face (x by z) is drawn true to scale, depth recedes at `angle`. No perspective, shading, lighting or rotation.
- Floor grid at x and y ticks, height gridlines on the back and left walls, box edges in `rule-solid`.
- Every point drops a dashed line to a small foot on the floor, so its x and y can be read against the floor grid and its height against the walls.
- Points are painted far to near; 1–2 focal points in `accent` and named.

## When this chart is allowed

The skill's rule (decision-tree.md §4): "**3D charts.** Almost never. 3D bar charts and 3D pies distort all the encodings the chart is supposedly using (length, area, angle) by adding depth distortion. Exceptions: genuine 3D phenomena where the third axis is meaningful (terrain, molecular structure) and the viewer can rotate."

This page is static, so the viewer cannot rotate it. Use it only when all three are true: the audience is technical, the message is a joint shape that two 2-D views would split apart, and the depth axis is backed by drop lines. Otherwise use the better alternatives: [small multiples](type-small-multiples.md) of 2-D [scatters](type-scatter.md) (one panel per band of the third variable), or a [bubble](type-bubble.md) chart when the third variable is a coarse magnitude.

## Anti-patterns

- 3-D for decoration: any chart whose message survives in 2-D.
- Perspective, shading or tilted text to make it "look 3-D".
- Removing the drop lines: depth and height then become indistinguishable.
- Precise reading of the depth axis; put exact values in tooltips.

## Switch to

- Default → [small multiples](type-small-multiples.md) of 2-D [scatters](type-scatter.md).
- Third variable as rough magnitude → [bubble](type-bubble.md).
- Third variable as color over a grid → [heatmap](type-heatmap.md).
- Many variables → [parallel coordinates](type-parallel-coordinates.md) or [PCA](type-pca.md).
