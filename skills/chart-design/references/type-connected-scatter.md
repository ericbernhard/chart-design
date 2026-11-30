# Connected scatter plot

**Best for:** how two measures moved together over time (spend and conversion, price and volume): whether one led, lagged, or decoupled from the other.

**Decision-tree route:** NUMERIC → two numeric variables, ordered → *Connected Scatter*.
**Encoding:** position × position (rank 1); the connecting path carries time order.
**Example:** [`assets/example-connected-scatter.html`](../assets/example-connected-scatter.html) · [dark](../assets/example-connected-scatter-dark.html) · [full](../assets/example-connected-scatter-full.html)

## Spec

```json
{
  "type": "connected-scatter",
  "title": "Tickets per agent fell by a third after the help center launched, with no new hires",
  "source": "Illustrative data",
  "data": [{"quarter": "2026 Q3", "agents": 18, "tickets_per_agent": 280}, {"quarter": "2024 Q1", "agents": 10, "tickets_per_agent": 410}],
  "encoding": {"x": "agents", "y": "tickets_per_agent", "order": "quarter"},
  "focus": ["2026 Q3"],
  "options": {"x_title": "Support agents", "y_title": "Tickets per agent per month", "x_format": "int", "y_format": "int", "label_every": 0, "x_zero": true, "y_zero": true}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | Horizontal position |
| `y` | numeric | Vertical position |
| `order` | text, unique | The period name; rows are joined in data order (sort them by time first) |

| Option | Default | Effect |
|---|---|---|
| `label_every` | `0` (start, end and focus only) | Also label every nth period, where it fits without collision |
| `x_zero` / `y_zero` | `false` | Force that axis to start at zero: use it for any rate, money or retention axis |
| `x_title` / `y_title`, `x_format` / `y_format` | — | As in [scatter](type-scatter.md) |

**Anchors:** each `order` value, and any `"x,y"` pair in data units.

## Layout conventions

- Path in `muted` 1.75px with small chevrons at segment midpoints showing direction (skipped on segments under 22px).
- The start point is hollow, the end point one size up; both are always labelled. With no `focus`, the end point is the `accent`; otherwise the 1–2 focal periods are.
- Labels go through a collision-aware placer that also avoids the path itself.
- Tooltips carry the period and both values.

## Anti-patterns

- Unordered rows (the path then zig-zags through time).
- More than ~25–40 periods: the path tangles. The renderer rejects more than 40.
- No start/end labels: readers cannot tell which way time runs.
- Smoothing the path with curves that pass through values never observed.

## Switch to

- Time itself is the axis the reader needs → [multi-line](type-multi-line.md), or two aligned [line](type-line.md) charts.
- The points are not a sequence → [scatter](type-scatter.md).
- Only a start and an end → [slope](type-slope.md).
