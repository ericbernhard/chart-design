# Pie chart

**Best for:** two to four parts of one whole, when "what share of the total" is the literal message: pipeline by source, budget split across three programs.

**Decision-tree route:** CATEGORIC → one categoric variable → *Pie chart*, passed only by the §4 edge-case test below.
**Encoding:** angle (and arc length) of each wedge (Cleveland rank 4).
**Example:** [`assets/example-pie.html`](../assets/example-pie.html) · [dark](../assets/example-pie-dark.html) · [full](../assets/example-pie-full.html)

## When this chart is allowed

> **A3. Pie charts are allowed only for ≤4 categories *and* when part-to-whole is the explicit literal message.** Otherwise use a bar or stacked bar. — `rules-framework.md`

> **Pie chart.** Allowed if all three are true: (a) ≤4 categories, (b) part-to-whole is the literal message, (c) precise comparison between non-adjacent slices is not required. Otherwise: stacked bar or labeled bar chart. — `decision-tree.md` §4

The renderer enforces (a): five or more slices raise a `SpecError` citing rule A3 unless `options.allow_many_slices` is `true`. (b) and (c) are your call. When any of the three fails, use a sorted [bar](type-bar.md) with percentage labels, or a single [stacked bar](type-stacked-bar.md) / [percent stacked bar](type-percent-stacked-bar.md).

## Spec

```json
{
  "type": "pie",
  "title": "Inbound marketing sourced more than half of this year's new pipeline",
  "source": "Illustrative data",
  "data": [{"source": "Inbound marketing", "pipeline": 10300000},
           {"source": "Outbound", "pipeline": 4900000},
           {"source": "Partners", "pipeline": 2300000}],
  "encoding": {"x": "source", "y": "pipeline"},
  "focus": ["Inbound marketing"],
  "format": {"kind": "si", "prefix": "$", "precision": 1}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One wedge per category (must not repeat) |
| `y` | numeric, ≥ 0 | Wedge angle ∝ value / total |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | `"desc"` puts the largest wedge at 12 o'clock; anything else keeps data order |
| `donut` | `0` | Inner-radius ratio 0–0.8; above 0.35, shares are printed inside wedges ≥ 28° |
| `allow_many_slices` | `false` | `true` renders 5+ slices (rule A3 override; you own the justification) |
| `align` | `"left"` when annotated | With annotations the pie shifts left to free the right side for callouts; `"center"` keeps it centered |

**Anchors:** each category key, at the end of its label.

## Layout conventions

- Wedges start at 12 o'clock and run clockwise, largest first; 2px `paper` separators.
- Every wedge is tagged `data-enc="angle"` with its sweep; `verify_marks.py` checks the sweeps are ∝ value and sum to ≤ 360°.
- Labels sit in two columns just outside the circle, joined to their wedges by elbow leaders: name in sans 12px 600, then `share · value` in mono 11px. Never a legend.
- With a `focus`, that wedge is `accent` and the rest `muted`; without one, wedges take the series palette.

## Anti-patterns

- More than four slices, or two slices within a few points of each other (readers can't rank them by angle).
- Exploded, 3D, or shadowed wedges.
- A legend instead of direct labels.
- Pies side by side to compare composition across groups: use a [percent stacked bar](type-percent-stacked-bar.md).
- Shares that don't add up to a meaningful whole (multi-select survey answers).

## Switch to

- More than four parts, or ranking matters → sorted [bar](type-bar.md) with % labels.
- Composition compared across several groups → [percent stacked bar](type-percent-stacked-bar.md) or [stacked bar](type-stacked-bar.md).
- Many parts with hierarchy → [treemap](type-treemap.md).
