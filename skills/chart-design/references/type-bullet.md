# Bullet graph

**Best for:** several KPIs against their targets on one screen, each with qualitative bands (poor / fair / good): an operating scorecard, a quota tracker.

**Decision-tree route:** CATEGORIC AND NUMERIC → one numeric per category, with a reference value → *Barplot* plus a target mark (Few's bullet graph, the gauge replacement).
**Encoding:** length from zero for the measure (Cleveland rank 3); position for the target (rank 1); lightness for the qualitative bands.
**Example:** [`assets/example-bullet.html`](../assets/example-bullet.html) · [dark](../assets/example-bullet-dark.html) · [full](../assets/example-bullet-full.html)

## Spec

```json
{
  "type": "bullet",
  "title": "Activation is the one Q2 goal still well short of target",
  "source": "Illustrative data",
  "data": [{"measure": "Activation rate", "unit": "share of new accounts", "actual": 0.41,
            "target": 0.55, "poor": 0.40, "fair": 0.50, "good": 0.65}],
  "encoding": {"x": "measure", "y": "actual", "target": "target",
               "ranges": ["poor", "fair", "good"], "unit": "unit"},
  "focus": ["Activation rate"],
  "options": {"range_labels": ["Poor", "Fair", "Good"], "formats": {"Activation rate": "pct"}}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One bullet per measure, top to bottom in data order |
| `y` | numeric ≥ 0 | The measure bar's length from zero |
| `target` | numeric (optional) | Target tick |
| `ranges` | list of 1–5 numeric columns | Upper bound of each qualitative band, poor first; the last band extends to the scale end |
| `unit` | text (optional) | Small mono line under the measure name |

| Option | Default | Effect |
|---|---|---|
| `formats` | spec `format` | Map of measure → number format for its value, target and ticks |
| `range_labels` | — | One name per band, printed above the first bullet |
| `shared_scale` | `false` | `true` puts every row on one scale with ticks only under the last row (use when the units match) |

**Anchors:** each measure (end of its bar) and `<measure>:target` (top of the target tick).

## Layout conventions

- Each row has its own zero-based scale that ends where the last band (or the value/target) ends; ticks under every row. The measure rect carries `data-enc="len-x"` per row scale and the chart declares `data-baseline-zero="true"`.
- Bands are `muted` tints, darkest = poor (alpha 0.36 → 0.10). Never red/amber/green.
- Measure bar one third of the band's height, `muted`; the focal measure in `accent`.
- Target: a short perpendicular 3px line in `link`.
- Right column: the value (mono) and "target X" in `link`.

## Anti-patterns

- Gauges or dials for the same data (Few's reason for the design).
- Traffic-light band colors: they fight the accent and fail for color-blind readers.
- Comparing bar lengths across rows that use different scales.
- A measure axis that doesn't start at zero (the bar is a length).

## Switch to

- No targets or bands, just values → [bar](type-bar.md).
- Trend over time is the question → [sparkline](type-sparkline.md) table.
- Two values per item where the change is the story → [slope](type-slope.md).
