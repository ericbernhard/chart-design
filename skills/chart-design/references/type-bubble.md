# Bubble chart

**Best for:** two numeric variables plus a coarse sense of size (revenue, headcount, population) for a dozen or two named items: "big and slow" versus "small and fast" in one view.

**Decision-tree route:** NUMERIC → two numeric, not ordered, few points → *Bubble plot*; three numeric, not ordered → *Bubble Plot*.
**Encoding:** position × position (rank 1) plus area (Cleveland rank 5) for the third value.
**Example:** [`assets/example-bubble.html`](../assets/example-bubble.html) · [dark](../assets/example-bubble-dark.html) · [full](../assets/example-bubble-full.html)

## Spec

```json
{
  "type": "bubble",
  "title": "Partners bring the cheapest customers on the smallest budget; paid social the costliest",
  "source": "Illustrative data",
  "data": [{"channel": "Paid social", "conversion": 0.009, "cac_k": 20.0, "spend": 1100000}, {"channel": "Paid search", "conversion": 0.02, "cac_k": 12.5, "spend": 1400000}],
  "encoding": {"x": "conversion", "y": "cac_k", "size": "spend", "label": "channel"},
  "focus": ["Partners", "Paid social"],
  "options": {"x_title": "Lead-to-customer conversion", "y_title": "Marketing CAC", "x_format": {"kind": "pct", "precision": 0}, "y_format": {"kind": "int", "prefix": "$", "suffix": "k"}, "size_title": "Annual spend", "size_format": {"kind": "si", "prefix": "$"}}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | Horizontal position |
| `y` | numeric | Vertical position |
| `size` | numeric ≥ 0 | Circle **area** (radius ∝ √value) |
| `label` | text (optional) | Names each bubble: label, tooltip, anchor, focus key |

| Option | Default | Effect |
|---|---|---|
| `max_radius` | `min(42, plot height / 9)` px | Radius of the largest value |
| `size_title` | the size column | Title of the size key |
| `size_format` | `format` | Number format for the size key and tooltips |
| `x_title` / `y_title`, `x_format` / `y_format` | — | As in [scatter](type-scatter.md) |

Default size is `doc-wide` (1200×600): the right margin holds the size key.

**Anchors:** each bubble label, and any `"x,y"` pair in data units.

## Layout conventions

- Area ∝ value: every bubble and every key circle carries an area tag, and `verify_marks.py` checks πr² ∝ value within 5% (rule 10).
- Largest bubbles are drawn first so small ones stay visible on top; fills are translucent with a full-strength outline.
- Size key: nested circles at values on the scale's half-step grid (so the printed value is exact), bottom-aligned, in the right margin.
- Labels: focal bubbles always, in `accent`; the rest in `ink` where they fit clear of every bubble and label.

## When this chart is allowed

The skill's rule (decision-tree.md §4): "**Bubble charts.** Encode third variable as bubble *area*, not diameter. Even so, viewers will under-estimate large bubbles relative to small ones. Pair with a label or use only when the third variable is a coarse signal (high/medium/low)." And §2: bubbles encode magnitude with area (rank 5); use them "only when the third variable is a coarse magnitude signal, not a precise comparison."

Use a bubble chart only when the reader needs size as a rough signal next to a two-variable relationship. When the size values must be compared precisely, use a [scatter](type-scatter.md) of the two positional variables plus a sorted [bar chart](type-bar.md) or [dot plot](type-dot-plot.md) of the third, or [small multiples](type-small-multiples.md).

## Anti-patterns

- Radius proportional to value (a value twice as large looks four times as large).
- Negative sizes; the renderer rejects them.
- More than ~30 bubbles: occlusion hides the small ones.
- Reading exact sizes off the circles; put them in labels or tooltips.

## Switch to

- Size is not needed → [scatter](type-scatter.md).
- The third variable needs precise comparison → [scatter](type-scatter.md) + [bar](type-bar.md).
- Positions are geographic → [bubble map](type-bubble-map.md).
