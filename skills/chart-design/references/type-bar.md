# Bar chart

**Best for:** comparing one quantity across categories: win rate by lead source, revenue by region, adoption by feature. The comparison between bars is the message.

**Decision-tree route:** CATEGORIC → one categoric variable → *Barplot*; CATEGORIC AND NUMERIC → one numeric + one categoric → *Barplot*.
**Encoding:** length on a common zero baseline (Cleveland rank 3).
**Example:** [`assets/example-bar.html`](../assets/example-bar.html) · [dark](../assets/example-bar-dark.html) · [full](../assets/example-bar-full.html)

## Spec

```json
{
  "type": "bar",
  "title": "Partner-sourced deals win at more than twice the rate of paid social",
  "source": "Illustrative data",
  "data": [{"source": "Partners", "win_rate": 0.34}, {"source": "Events", "win_rate": 0.29}],
  "encoding": {"x": "source", "y": "win_rate"},
  "focus": ["Partners"],
  "format": "pct"
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One bar per category |
| `y` | numeric | Bar length; negatives grow left/down from zero |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | `"desc"`, `"asc"`, or `"none"` (keep data order: use for ordinal categories such as age bands) |
| `orientation` | vertical ≤6 bars, else horizontal | Horizontal when labels are long or bars are many |
| `value_title` | — | Value-axis title (uppercase mono) |

**Anchors:** each category key (annotation sits above the value label).

## Layout conventions

- Value axis always includes zero; the renderer forces it and declares `data-baseline-zero="true"` (rule 9).
- Sorted by value unless the categories have an inherent order (rule: rank reads top to bottom).
- Direct value labels on every bar, mono 11px; the focal bar's label in `accent`. No legend.
- Gridlines on the value axis only, in `rule`; the zero line in `rule-solid`.
- Bar gap ≈ 30% of the pitch. Square bar ends (a rounded end misstates the value).

## Anti-patterns

- Truncated value axis. A bar is a length; cutting the axis multiplies the visible difference (lie factor > 1).
- Accent on more than one or two bars.
- Rotated category labels: switch to horizontal instead.
- More than ~12 bars: use a [dot plot](type-dot-plot.md) or [lollipop](type-lollipop.md).
- Alphabetical order for nominal categories.

## Switch to

- Two categorical dimensions → [grouped bar](type-grouped-bar.md) or [stacked bar](type-stacked-bar.md).
- Zero isn't a meaningful value (heights, temperatures) → [dot plot](type-dot-plot.md).
- Two values per category where the gap is the story → [slope](type-slope.md) or a dot plot with two series.
- Progress against a target → [bullet](type-bullet.md).
