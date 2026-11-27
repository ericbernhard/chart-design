# Circular barplot

**Best for:** a sorted ranking of 12–40 categories where a compact, striking overall shape (a long head, a short tail) is the message, not exact comparison: completions by specialty, sessions by country.

**Decision-tree route:** CATEGORIC → one categoric variable → *Circular barplot*. Cleveland filter (decision-tree §3, Example A): bars on a circle lose the common baseline, so it ranks below a straight bar chart; use it for shape, not precise rank.
**Encoding:** radial length from an inner ring (between Cleveland ranks 2 and 3); bars are drawn as annular wedges, which `verify_marks.py` can't measure, so they carry `data-v` but no `data-enc` tag. The radial scale is linear from the ring and always includes zero.
**Example:** [`assets/example-circular-bar.html`](../assets/example-circular-bar.html) · [dark](../assets/example-circular-bar-dark.html) · [full](../assets/example-circular-bar-full.html)

## Spec

```json
{
  "type": "circular-bar",
  "title": "Five specialties account for three of every five course completions",
  "source": "Illustrative data",
  "data": [{"specialty": "Nursing", "completions": 4820}, {"specialty": "Dental", "completions": 3910}, {"specialty": "Pharmacy", "completions": 2780}],
  "encoding": {"x": "specialty", "y": "completions"},
  "focus": ["Nursing"]
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One bar per category (at least 3, must not repeat) |
| `y` | numeric, ≥ 0 | Radial length beyond the inner ring |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | `"desc"`, `"asc"`, or `"none"` |
| `inner` | `0.3` | Inner-ring radius as a share of the outer radius |
| `value_title` | — | Small mono caption in the center hole |

Default size is `doc-tall` (960×720); the renderer raises a `SpecError` if labels leave a radius under 120px.

**Anchors:** each category key, at the end of its label.

## Layout conventions

- Bars run clockwise from 12 o'clock, longest first; an empty wedge at the top holds the radial tick labels (mono 10px, `soft`).
- Circular gridlines in `rule` at each tick; the inner ring (zero) in `rule-solid`.
- Labels are horizontal (never rotated): name in sans 11px 500, value in mono 11px, anchored outward by side. A label that would collide with an earlier one is pushed out along its radius and joined to its bar by a thin leader.
- One focal bar in `accent`; the rest `muted`.

## Anti-patterns

- Using it when ranking precision is the point: outer bars look wider and there is no common baseline.
- Unsorted bars: the spiral shape is the whole reason to use this form.
- Fewer than ~10 categories (a straight bar chart is clearer) or negative values (bars can only grow outward).
- Rotated labels that follow the circle.

## Switch to

- Ranking is the point → sorted [bar](type-bar.md) or [lollipop](type-lollipop.md).
- Many categories and long labels → [dot plot](type-dot-plot.md).
- Shares of one whole → [treemap](type-treemap.md) or [stacked bar](type-stacked-bar.md).
