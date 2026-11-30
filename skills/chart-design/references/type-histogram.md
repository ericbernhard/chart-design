# Histogram

**Best for:** the shape of one numeric variable: response times, deal sizes, ages, scores. Center, spread, skew, gaps and a long tail, and how much of the population sits past a threshold.

**Decision-tree route:** NUMERIC → one numeric variable → *Histogram*.
**Encoding:** length on a common zero baseline (Cleveland rank 3); each bar's height is the count in one equal-width bin.
**Example:** [`assets/example-histogram.html`](../assets/example-histogram.html) · [dark](../assets/example-histogram-dark.html) · [full](../assets/example-histogram-full.html)

## Spec

```json
{
  "type": "histogram",
  "title": "Most new deals land under $20k ACV; one in 16 goes to deal-desk review above $50k",
  "source": "Illustrative data",
  "data": [{"acv": 13100}, {"acv": 12800}, {"acv": 13400}],
  "encoding": {"x": "acv"},
  "format": "int",
  "x_format": {"kind": "si", "prefix": "$"},
  "options": {"bin_width": 5000, "bin_start": 0, "threshold": {"value": 50000, "label": "Deal-desk review", "highlight": "above"}}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | One row per observation; the renderer bins and counts |

| Option | Default | Effect |
|---|---|---|
| `bin_width` | Freedman–Diaconis, rounded to a nice step | Width of every bin, in data units. Set it: bin width is an editorial choice |
| `bin_start` | first multiple of `bin_width` at or below the minimum | Left edge of the first bin (e.g. `0` for durations) |
| `threshold` | — | `{"value", "label", "highlight": "above"\|"below"}`: a `link` dashed reference line, the share of observations past it in its label, and the bins on the highlighted side drawn in `accent` |
| `show_median` | `true` | Solid `ink` median line, labelled in the top margin |
| `x_title` / `y_title` | — / `"Count"` | Axis titles |

`x_format` (spec level) formats the value ticks and labels; counts use `format`.

**Anchors:** each bin's lower edge as a plain number (`"24"`, `"2.5"`), `"median"`, `"threshold"`. `focus` takes bin lower edges.

## Layout conventions

- Count axis always starts at zero; bars carry length tags and the chart declares `data-baseline-zero="true"` (rule 9).
- Bins touch, with a 1px seam: the axis is continuous, so a gap would suggest missing ranges.
- Bars in `muted`; the threshold side (one group) or 1–2 focal bins in `accent`.
- Reference-line labels sit in the top margin, staggered on two rows so they never collide; lines run the full plot height.
- Tooltips carry each bin's range, count and share of the total.

## Anti-patterns

- Unequal bin widths. Height then misstates density; if ranges must differ, plot density, not count.
- A truncated count axis.
- So few bins that a second peak disappears, or so many that noise looks like structure. Try two widths before choosing.
- Overlaying two histograms in translucent colors: switch to [density](type-density.md).
- Using a histogram for categories (that is a [bar chart](type-bar.md)).

## Switch to

- Two or three groups compared → [density](type-density.md) or [violin](type-violin.md).
- Many groups (months, cohorts) → [ridgeline](type-ridgeline.md).
- Fewer than ~30 observations → [strip](type-strip.md): show every value.
- Summary per group is enough → [box plot](type-box-plot.md).
