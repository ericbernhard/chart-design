# Box plot

**Best for:** comparing the center and spread of one numeric variable across a handful of groups (teams, sites, plans), and spotting outliers.

**Decision-tree route:** CATEGORIC AND NUMERIC → one numeric + one categoric → *Boxplot*; NUMERIC → two (few points), three, or more than three numeric variables → *Boxplot*.
**Encoding:** position on a common scale (Cleveland rank 1) for the median, quartiles and whiskers.
**Example:** [`assets/example-box-plot.html`](../assets/example-box-plot.html) · [dark](../assets/example-box-plot-dark.html) · [full](../assets/example-box-plot-full.html)

## Spec

```json
{
  "type": "box-plot",
  "title": "Enterprise deals take more than three times as long to close as SMB, and vary far more",
  "source": "Illustrative data",
  "data": [{"segment": "SMB", "days": 15}, {"segment": "Enterprise", "days": 130}],
  "encoding": {"x": "segment", "y": "days"},
  "focus": ["Enterprise"],
  "options": {"sort": "none", "show_points": true, "value_title": "Days to close"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One box per group (≥3 values each) |
| `y` | numeric | One row per observation; the renderer computes the Tukey summary |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"none"` | `"median-desc"`, `"median-asc"`, or `"none"` (data order; use for ordinal groups) |
| `orientation` | vertical ≤7 short labels, else horizontal | `"vertical"` or `"horizontal"` |
| `show_points` | `false` | Jittered raw points behind each box (replaces the outlier circles) |
| `order` | first appearance | Explicit group order (with `sort: "none"`) |
| `value_title` | — | Value-axis title |
| `seed` | `7` | Jitter seed; the same spec always renders the same file |

`y_format` (or `format`) formats the value axis and median labels.

**Anchors:** each group key, just past the top of its whisker or furthest outlier.

## Layout conventions

- Tukey boxes: median (3px line), box from the 25th to the 75th percentile, whiskers to the furthest point within 1.5×IQR, outliers as hollow circles.
- All boxes `muted`; the focal group `accent`. Groups are separated by position, so they never need the series palette.
- Median value printed beside every box, the focal one in `accent`; `n=` under each category label (vertical) or at the end of each row (horizontal).
- The value axis is a position scale: it may start above zero.
- Tooltips carry the median, quartiles, whiskers and n.

## Anti-patterns

- A box over a two-peaked group: the box draws one wide blob. Check with `show_points` or a [violin](type-violin.md).
- Boxes for tiny groups (under ~8 values): the quartiles are noise; show a [strip](type-strip.md).
- Mean-and-error-bar "boxes" labelled as box plots.
- Accenting every box.

## Switch to

- Shape matters (bimodal, skewed) → [violin](type-violin.md).
- Few values per group → [strip](type-strip.md).
- One group, full shape → [histogram](type-histogram.md) or [density](type-density.md).
- Many ordered groups → [ridgeline](type-ridgeline.md).
