# Funnel chart

**Best for:** how many people or items survive each step of an ordered process (trial onboarding, a sales pipeline, a checkout) and where the biggest loss is.

**Decision-tree route:** Not on the data-to-viz tree (it is a process chart): CATEGORIC, ordered stages + one numeric → *Barplot*, centred and stacked in process order.
**Encoding:** length: each stage's bar width is linear in its count (Cleveland rank 3); bars are centred on a common axis, which preserves width ∝ value.
**Example:** [`assets/example-funnel.html`](../assets/example-funnel.html) · [dark](../assets/example-funnel-dark.html) · [full](../assets/example-funnel-full.html)

## Spec

```json
{
  "type": "funnel",
  "title": "Most trials stall at connecting data: only 36% get past it",
  "source": "Illustrative data",
  "data": [{"stage": "Started trial", "accounts": 9640},
           {"stage": "Created a project", "accounts": 7810},
           {"stage": "Connected data", "accounts": 2810}],
  "encoding": {"x": "stage", "y": "accounts"},
  "focus": ["Connected data"]
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric, process order | One bar per stage, top to bottom in data order |
| `y` | numeric ≥ 0, non-increasing | Bar width |

| Option | Default | Effect |
|---|---|---|
| — | — | No options |

**Anchors:** each stage (right edge of its bar) and `<stage>:left` (left edge).

## Layout conventions

- Every stage rect carries `data-enc="len-x"` and the chart declares `data-baseline-zero="true"`: widths are proportional to counts, top stage = full width.
- Faint `muted` 0.10 trapezoids between bars show the loss.
- Columns at the right: COUNT (mono) and FROM PREVIOUS (stage-to-stage conversion), with an end-to-end conversion line under the funnel.
- Bars `muted`; the focal stage's bar, name, count and conversion in `accent`.
- A stage larger than the one before is rejected: that isn't one cohort moving through a process.

## Anti-patterns

- Mixing cohorts or periods across stages: conversion rates become meaningless.
- 3D cones or area-scaled shapes: width must be linear in the count.
- Leaving the reader to eyeball conversion; print it.
- Equal-height "funnel" graphics where widths are decorative and not data.

## Switch to

- Stages aren't one cohort, or counts can rise → [bar](type-bar.md).
- Where items go after each stage (branches) → [sankey](type-sankey.md).
- Conversion over time → [multi-line](type-multi-line.md) of each step's rate.
