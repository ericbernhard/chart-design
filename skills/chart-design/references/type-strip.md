# Strip plot

**Best for:** every individual value per group when n is small enough to see each one (≈10–150 per group), especially when one named observation is the story.

**Decision-tree route:** CATEGORIC AND NUMERIC → one numeric + one categoric (the raw-data form of *Boxplot*); NUMERIC → one numeric variable, few points.
**Encoding:** position on a common scale (Cleveland rank 1), one dot per observation.
**Example:** [`assets/example-strip.html`](../assets/example-strip.html) · [dark](../assets/example-strip-dark.html) · [full](../assets/example-strip-full.html)

## Spec

```json
{
  "type": "strip",
  "title": "Sam P. discounts a median 19%, more than double the rest of the team",
  "source": "Illustrative data",
  "data": [{"rep": "Dana R.", "deal": "Deal 1001", "discount": 7.8},
           {"rep": "Sam P.", "deal": "Deal 1072", "discount": 8.4}],
  "encoding": {"x": "rep", "y": "discount", "label": "deal"},
  "focus": ["Sam P."],
  "format": {"kind": "fixed1", "suffix": "%"},
  "options": {"orientation": "horizontal", "sort": "median-desc", "value_title": "Discount off list"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | categoric | One strip per group |
| `y` | numeric | The value; one row per observation |
| `label` | text (optional) | Names each point: tooltip, anchor, and focus key |

| Option | Default | Effect |
|---|---|---|
| `orientation` | `"horizontal"` | Strips as rows (`"horizontal"`) or columns (`"vertical"`) |
| `sort` | `"none"` | `"median-desc"`, `"median-asc"`, `"none"` |
| `jitter` | `0.7` | Share of the strip width used to spread dots (0 = a single line) |
| `radius` | `3.5` (≤400 points), else `2.5` | Dot radius |
| `seed` | `7` | Jitter seed; the same spec renders the same file |
| `order` | first appearance | Explicit group order |
| `value_title` | — | Value-axis title |

**Anchors:** each group key (end of its median bar), each point label.

## Layout conventions

- Dots `muted` at 0.55 opacity with a `paper` halo, so stacks read as darker.
- A short `ink` median bar across each strip, its value printed beside it; `n=` at the end of each row.
- Focus a point by its label (it turns `accent`, grows, and is named in place) or a whole group.
- Jitter is deterministic (`stats.seeded`) and carries no meaning; the reader is told so in the notes.

## Anti-patterns

- Hundreds of dots per strip: they merge into a smear.
- Reading the cross-strip position as a variable.
- Unlabelled focal dots: if one observation is the story, name it.

## Switch to

- More than ~150 values per group → [violin](type-violin.md) or [box plot](type-box-plot.md).
- One group, its shape is the point → [histogram](type-histogram.md).
- Many ordered groups → [ridgeline](type-ridgeline.md).
- One value per category → [dot plot](type-dot-plot.md).
