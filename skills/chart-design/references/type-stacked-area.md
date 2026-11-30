# Stacked area chart

**Best for:** a total over time and the parts that make it up, when the total's trajectory is the headline and one part's contribution is the story.

**Decision-tree route:** TIME SERIES → several variables → *Stacked area chart*; NUMERIC → three or more numeric, ordered → *Stacked area*.
**Encoding:** position of the top edge for the total (Cleveland rank 1); band thickness (length) for each part, on a shared baseline only for the bottom band.
**Example:** [`assets/example-stacked-area.html`](../assets/example-stacked-area.html) · [dark](../assets/example-stacked-area-dark.html) · [full](../assets/example-stacked-area-full.html)

## Spec

```json
{
  "type": "stacked-area",
  "title": "Website sessions grew 50%, and organic search brought three quarters of the gain",
  "source": "Illustrative data",
  "data": [{"month": "2025-01", "source": "Organic search", "sessions": 31000},
           {"month": "2025-01", "source": "Direct", "sessions": 21000}],
  "encoding": {"x": "month", "y": "sessions", "series": "source"},
  "focus": ["Organic search"],
  "format": {"kind": "si"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | date (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`) | Time, left to right |
| `y` | numeric ≥ 0, no nulls | Band thickness |
| `series` | categoric | One band per series |

| Option | Default | Effect |
|---|---|---|
| `order` | focus first, then data order | List of every series, bottom → top |
| `value_title` | — | Value-axis title |

**Anchors:** each series name (band middle at the last date), `<series>:<date>` (top edge of that band at that date), and each date (top of the stack).

## Layout conventions

- The value axis starts at zero (`data-baseline-zero="true"`); the zero line is `rule-solid`.
- The focal series goes on the bottom, where it sits on the common baseline and reads as precisely as the total.
- Focal band `accent` fill 0.35 with a 2px edge; other bands `muted` at alternating 0.20 / 0.10 with 1.25px edges, so neighbours stay distinct. Without `focus` and ≤6 series: series palette at 0.30.
- End labels: each band's name and last value at the band's middle, plus a `Total` label at the top edge; collision-avoided with leaders.
- Every series needs a value at every date; a null is rejected (a gap in a stack has no honest drawing).

## Anti-patterns

- Expecting readers to track a middle band's trend: its baseline moves.
- More than ~5 bands.
- Nulls filled with 0 silently. Give 0 only when the value truly was zero.
- Negative values (rejected): a stack can't hold them.

## Switch to

- Each part's own trend matters more than the total → [multi-line](type-multi-line.md) or [small multiples](type-small-multiples.md).
- The mix, not the size, is the message → [percent stacked area](type-percent-stacked-area.md).
- Few time points, discrete periods → [stacked bar](type-stacked-bar.md).
- One series → [area](type-area.md).
