# Lollipop chart

**Best for:** ranking 10–25 categories by one value where bars would be a wall of ink: quota attainment by rep, completions by course, tickets by product area.

**Decision-tree route:** CATEGORIC → one categoric variable → *Lollipop*; CATEGORIC AND NUMERIC → one numeric + one categoric → *Lollipop*.
**Encoding:** length of the stem from a common zero baseline (Cleveland rank 3), with the dot marking the value's position.
**Example:** [`assets/example-lollipop.html`](../assets/example-lollipop.html) · [dark](../assets/example-lollipop-dark.html) · [full](../assets/example-lollipop-full.html)

## Spec

```json
{
  "type": "lollipop",
  "title": "Seven of 12 account executives hit quota; the top rep closed 142%",
  "source": "Illustrative data",
  "data": [{"rep": "Dana R.", "attainment": 1.42}, {"rep": "Luis M.", "attainment": 1.27}],
  "encoding": {"x": "rep", "y": "attainment"},
  "focus": ["Dana R."],
  "format": "pct"
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One lollipop per category (must not repeat) |
| `y` | numeric | Stem length from zero; negatives grow left/down |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | `"desc"`, `"asc"`, or `"none"` (keep data order for ordinal categories) |
| `orientation` | `"horizontal"` | `"vertical"` for a few short labels |
| `value_title` | — | Value-axis title (uppercase mono) |

**Anchors:** each category key, just past its value label.

## Layout conventions

- The stem is a 2px rect tagged as a length (`data-enc="len-x"`), so `verify_marks.py` checks it is proportional to the value; the chart declares `data-baseline-zero="true"`.
- Dot r=5 (`muted`), focal dot r=6 in `accent` with a 1px `paper` halo; value label mono 11px past the dot.
- Category labels sans 12px 600 to the left; the focal label in `accent`. No legend.
- Gridlines on the value axis only, zero line in `rule-solid`.

## Anti-patterns

- A value axis that doesn't start at zero: the stem is a length, so a cut axis exaggerates it. If zero is meaningless, drop the stems and use a [dot plot](type-dot-plot.md).
- Alphabetical order for nominal categories.
- Accent on more than one or two lollipops.
- Two values per category drawn as two lollipops on one row: use a [dot plot](type-dot-plot.md) with a series.

## Switch to

- Fewer than ~8 categories, or totals that should feel heavy → [bar](type-bar.md).
- Zero isn't a meaningful value (scores, temperatures) → [dot plot](type-dot-plot.md).
- Two categorical dimensions → [grouped bar](type-grouped-bar.md).
- 20–40 categories where the overall shape matters more than exact rank → [circular bar](type-circular-bar.md).
