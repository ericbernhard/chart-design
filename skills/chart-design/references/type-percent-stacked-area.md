# Percent stacked area chart

**Best for:** how the mix of a total shifts over time (payment methods, traffic sources, plan tiers) when share matters more than size.

**Decision-tree route:** TIME SERIES → several variables → *Percent stacked area chart*.
**Encoding:** band thickness as a share of 100% (length); the bottom and top bands sit on fixed edges.
**Example:** [`assets/example-percent-stacked-area.html`](../assets/example-percent-stacked-area.html) · [dark](../assets/example-percent-stacked-area-dark.html) · [full](../assets/example-percent-stacked-area-full.html)

## Spec

```json
{
  "type": "percent-stacked-area",
  "title": "Negotiation-stage deals doubled their share of open pipeline to 21%",
  "source": "Illustrative data",
  "data": [{"month": "2025-11", "stage": "Negotiation", "pipeline_k": 1500},
           {"month": "2025-11", "stage": "Proposal", "pipeline_k": 2900}],
  "encoding": {"x": "month", "y": "pipeline_k", "series": "stage"},
  "focus": ["Negotiation"],
  "options": {"order": ["Negotiation", "Proposal", "Demo", "Discovery"]}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric ≥ 0, no nulls | Raw amount or share; each date is normalised to 100% |
| `series` | categoric | One band per series |

| Option | Default | Effect |
|---|---|---|
| `order` | focus first, then data order | List of every series, bottom → top |
| `value_title` | — | Value-axis title |

**Anchors:** each series name, `<series>:<date>` (top edge of that band), and each date.

## Layout conventions

- The axis runs 0% to 100% and is always zero-based; ticks are formatted as percentages whatever `format` says.
- Focal series on the bottom edge in `accent`; others `muted` at alternating tints (or the series palette when there is no focus).
- End labels give each band's latest share.
- Tooltips give the raw value and its share of that date's total.
- A date where every series is 0 is rejected (no share to show).

## Anti-patterns

- Hiding the total: a rising share can be a falling amount. State the total's trend in the subtitle.
- Reading middle bands as trends.
- Using it when the parts don't add up to a meaningful whole.

## Switch to

- Size matters as well as mix → [stacked area](type-stacked-area.md).
- Each part's level matters → [multi-line](type-multi-line.md).
- Two time points only → [slope](type-slope.md) or a [percent stacked bar](type-percent-stacked-bar.md).
