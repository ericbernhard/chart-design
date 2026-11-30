# Streamgraph

**Best for:** the rise and fall of many categories over a long period (topics, genres, product areas), read as an overview of rhythm and turnover rather than as values.

**Decision-tree route:** TIME SERIES → one variable → *Stream graph*; NUMERIC → three or more numeric, ordered → *Stream graph*.
**Encoding:** band thickness (length) only. There is no zero baseline by design: the centre line wanders (Byron & Wattenberg wiggle) to keep slopes small.
**Example:** [`assets/example-streamgraph.html`](../assets/example-streamgraph.html) · [dark](../assets/example-streamgraph-dark.html) · [full](../assets/example-streamgraph-full.html)

## Spec

```json
{
  "type": "streamgraph",
  "title": "AI features is now the largest content topic, a year after being the smallest",
  "source": "Illustrative data",
  "data": [{"month": "2024-11", "topic": "AI features", "reads": 150},
           {"month": "2024-11", "topic": "Product tutorials", "reads": 1900}],
  "encoding": {"x": "month", "y": "reads", "series": "topic"},
  "focus": ["AI features"]
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric ≥ 0, no nulls | Band thickness |
| `series` | categoric | One band per series |

| Option | Default | Effect |
|---|---|---|
| `order` | inside-out | List of every series, bottom → top. Default puts early-peaking series in the middle, late ones outside |

**Anchors:** each series name (its label position), `<series>:<date>` (top edge of the band), and each date (top of the stream).

## Layout conventions

- No value axis and no zero line. The SVG declares `data-baseline-zero="false"`, and no mark carries a length tag, because vertical position means nothing here.
- A thickness key at the top left ("band thickness 200") gives the scale.
- Straight segments between observations; no spline smoothing that invents peaks.
- Labels sit inside each band at its thickest interior point (text color picked by luminance); a band too thin for its name is labelled at the right end instead.
- With `focus`: the focal band `accent` at 0.75, the rest `muted` tints at alternating 0.30 / 0.18, with `paper` hairlines between bands. Without focus and ≤6 series: series palette at 0.75.

## Anti-patterns

- Reading exact values or totals from it: there is no axis to read them on.
- Using it for fewer than ~4 series or a short period; a stacked area or multi-line is clearer.
- Traffic-light or rainbow palettes across many bands.

## Switch to

- Values or totals must be read → [stacked area](type-stacked-area.md).
- Each category's shape matters → [small multiples](type-small-multiples.md).
- Few categories → [multi-line](type-multi-line.md).
