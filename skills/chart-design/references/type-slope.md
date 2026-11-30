# Slope chart

**Best for:** how each of several items changed between exactly two points (last year vs this year, before vs after a change) when direction and size of change are the message.

**Decision-tree route:** TIME SERIES → several variables, two time points → *Slope* (Knaflic's before/after pattern); rules-framework E3 (sequence → slope graphs).
**Encoding:** position on a common scale at each end (Cleveland rank 1); the slope between them carries change (rank 4).
**Example:** [`assets/example-slope.html`](../assets/example-slope.html) · [dark](../assets/example-slope-dark.html) · [full](../assets/example-slope-full.html)

## Spec

```json
{
  "type": "slope",
  "title": "Enterprise win rate doubled to 30% after the pricing change",
  "source": "Illustrative data",
  "data": [{"period": "FY2025", "segment": "Enterprise", "win_rate": 0.151},
           {"period": "FY2025", "segment": "SMB", "win_rate": 0.27}],
  "encoding": {"x": "period", "y": "win_rate", "series": "segment"},
  "focus": ["Enterprise"],
  "format": {"kind": "pct", "precision": 0}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | two periods (dates or labels such as "Before"/"After") | Left and right column; dates are sorted, other labels keep data order |
| `y` | numeric | Value at each end |
| `series` | categoric | One line per item; every item needs both periods |

| Option | Default | Effect |
|---|---|---|
| `zero` | `true` | `false` lets the scale floor rise; the chart prints "scale floor X, not 0" under the left column |
| `span` | `460` | Pixel distance between the two columns (shrinks to fit the labels) |

**Anchors:** each item (its right end), `<item>:<period>` for either end, and `<item>:change` (the line's midpoint).

## Layout conventions

- Two vertical rules mark the periods, with the period names above them; no other axis.
- Labels at both ends: "Name value" on the left, "value Name" on the right, pushed apart vertically so they never overlap.
- With `focus`: focal line `accent` 2.5px, others `muted` 1.5px. Without `focus` and ≤6 items: series palette.
- The columns sit centred with a bounded gap, so slopes aren't flattened on a wide canvas.

## Anti-patterns

- More than two periods squeezed into a slope (rejected): use a multi-line.
- Implying a straight path between the two points; the middle is unknown.
- A raised floor without saying so (the chart states it when `zero` is false).

## Switch to

- More than two time points → [multi-line](type-multi-line.md).
- Many items where rank matters more than change → [dot plot](type-dot-plot.md) with one dot per period.
- One item → just state the two numbers, or a [bar](type-bar.md) pair.
