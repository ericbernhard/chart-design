# Violin plot

**Best for:** comparing distribution shape across groups when a box would hide two peaks, a heavy skew, or a cluster at one end.

**Decision-tree route:** CATEGORIC AND NUMERIC → one numeric + one categoric → *Violin*; NUMERIC → three or more numeric variables → *Violin*.
**Encoding:** position on a common value axis (Cleveland rank 1) plus width for relative frequency.
**Example:** [`assets/example-violin.html`](../assets/example-violin.html) · [dark](../assets/example-violin-dark.html) · [full](../assets/example-violin-full.html)

## Spec

```json
{
  "type": "violin",
  "title": "High-priority tickets split in two: same-day fixes and three-day engineering waits",
  "source": "Illustrative data",
  "data": [{"priority": "Urgent", "hours": 5.3}, {"priority": "High", "hours": 51.0}],
  "encoding": {"x": "priority", "y": "hours"},
  "focus": ["High"],
  "options": {"scale": "width", "value_title": "Hours to resolution"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One violin per group (≥5 values each) |
| `y` | numeric | One row per observation |

| Option | Default | Effect |
|---|---|---|
| `scale` | `"area"` | `"area"`: every violin encloses the same area; `"count"`: area ∝ group size; `"width"`: every violin has the same maximum width |
| `bw_adjust` | `1` | Multiplier on Silverman's bandwidth (0.1–5) |
| `sort` | `"none"` | `"median-desc"`, `"median-asc"`, `"none"` |
| `orientation` | vertical ≤7 short labels, else horizontal | `"vertical"` or `"horizontal"` |
| `order` | first appearance | Explicit group order |
| `value_title` | — | Value-axis title |

**Anchors:** each group key, at the violin's widest point (vertical) or just past its maximum (horizontal).

## Layout conventions

- Violins are trimmed at each group's observed minimum and maximum: no density is drawn where no data exists.
- Inside each: an `ink` bar for the middle half, a thin line for the 1.5×IQR whiskers, a `paper` dot for the median, its value printed beside it.
- `muted` outlines and tints; the focal group in `accent`.
- `n=` under each category label; the default `area` scale means width compares shape, not group size (say so if sizes differ a lot).

## Anti-patterns

- Violins for groups under ~30 values: the smoothing invents shape. Show the points.
- Width read as count when `scale` is `"area"`.
- Untrimmed violins running past the data into impossible values.
- Rainbow fills per group: position already separates them.

## Switch to

- Shape doesn't matter, only center and spread → [box plot](type-box-plot.md).
- Small n → [strip](type-strip.md).
- Many ordered groups → [ridgeline](type-ridgeline.md).
- Two or three groups on one axis → [density](type-density.md).
