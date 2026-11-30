# Percent stacked bar chart

**Best for:** comparing the mix (shares) across categories whose totals differ or don't matter: acquisition channel by customer segment, survey answers by department.

**Decision-tree route:** CATEGORIC → two categoric variables → *Percent stacked barplot*; CATEGORIC AND NUMERIC → several numeric + categoric → *Percent stacked barplot*.
**Encoding:** length of each share on a 0–100% scale; the left-hand (focal) part sits on a common baseline (Cleveland rank 3).
**Example:** [`assets/example-percent-stacked-bar.html`](../assets/example-percent-stacked-bar.html) · [dark](../assets/example-percent-stacked-bar-dark.html) · [full](../assets/example-percent-stacked-bar-full.html)

## Spec

```json
{
  "type": "percent-stacked-bar",
  "title": "Detractors fell from 24% to 14% of survey responses in a year, lifting NPS from 16 to 38",
  "source": "Illustrative data",
  "note": "n = 2,510 responses",
  "data": [{"quarter": "Q3 2026", "response": "Detractor (0-6)", "responses": 91},
           {"quarter": "Q3 2026", "response": "Passive (7-8)", "responses": 221},
           {"quarter": "Q3 2026", "response": "Promoter (9-10)", "responses": 338}],
  "encoding": {"x": "quarter", "series": "response", "y": "responses"},
  "focus": ["Detractor (0-6)"],
  "options": {"sort": "none"}
}
```

Data is long with raw counts or amounts; the renderer converts each bar to shares. Values must be ≥ 0.

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One bar per category |
| `series` | categoric (≤6) | One segment per part |
| `y` | numeric, ≥ 0 | Raw amount; drawn as its share of the bar's total |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` by the focal part's share; `"none"` without a focus | `"asc"`, `"desc"`, `"none"` |
| `orientation` | `"horizontal"` | `"vertical"` for a few short labels |
| `callout_space` | `0` | Pixels reserved on the right for annotations |

`focus` names one part: it turns `accent`, moves to the baseline, and orders the bars.

**Anchors:** each category key (right end of its bar), `category|part` above each segment, and (vertical) each part name.

## Layout conventions

- Each segment is tagged `data-enc="len-*"` with its **share** on one `share` scale; the chart declares `data-baseline-zero="true"`.
- Shares printed inside segments as whole percents that add to exactly 100 per bar (largest-remainder rounding); tooltips carry the raw value, total and exact share.
- Axis ticks at 0, 25, 50, 75, 100%.
- Parts labelled directly over the top bar; legend only as a fallback. Put the totals (n) in `note` or the subtitle, because the chart hides them.

## Anti-patterns

- Hiding that categories differ hugely in size: state n, or use a mosaic.
- Comparing middle segments across bars.
- More than six parts.
- Using it for a single category: that's one [pie](type-pie.md) or a single stacked bar.

## Switch to

- Totals matter → [stacked bar](type-stacked-bar.md).
- Both group size and mix matter → [mosaic](type-mosaic.md).
- Shares over continuous time → [percent stacked area](type-percent-stacked-area.md).
- Each part compared precisely across categories → [small multiples](type-small-multiples.md) or [dot plot](type-dot-plot.md).
