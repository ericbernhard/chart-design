# Parallel coordinates

**Best for:** comparing many observations across 3–8 numeric variables and showing which group stands apart, or where trade-offs between neighbouring variables lie: reps across scorecard measures, plans across price and features.

**Decision-tree route:** CATEGORIC → several categoric variables → *Parallel coordinates*; also the many-variable alternative to a [radar](type-radar.md) for many observations.
**Encoding:** position on parallel vertical axes, each with its own scale (Cleveland rank 2, non-aligned scales).
**Example:** [`assets/example-parallel-coordinates.html`](../assets/example-parallel-coordinates.html) · [dark](../assets/example-parallel-coordinates-dark.html) · [full](../assets/example-parallel-coordinates-full.html)

## Spec

```json
{
  "type": "parallel-coordinates",
  "title": "Dana R. tops quota attainment on mid-pack pipeline by winning over a third of her deals",
  "source": "Illustrative data",
  "data": [{"rep": "Dana R.", "Pipeline created ($k)": 2150, "Win rate (%)": 35, "Avg deal ($k)": 17.5, "Cycle (days)": 58, "Quota attainment (%)": 116}, {"rep": "Avery B.", "Pipeline created ($k)": 2033, "Win rate (%)": 19, "Avg deal ($k)": 14.8, "Cycle (days)": 96, "Quota attainment (%)": 60}],
  "encoding": {"label": "rep", "columns": ["Pipeline created ($k)", "Win rate (%)", "Avg deal ($k)", "Cycle (days)", "Quota attainment (%)"]},
  "focus": ["Dana R."],
  "options": {"invert": ["Cycle (days)"], "callout_space": 215, "zero": ["Pipeline created ($k)", "Win rate (%)", "Avg deal ($k)", "Quota attainment (%)"]}
}
```

Data is wide: one row per observation (one line each).

| Channel | Column type | Meaning |
|---|---|---|
| `columns` | list of 3–8 numeric columns, required | The axes, left to right |
| `label` | any, optional | Line name (tooltips, focus, anchors) |
| `group` | categoric, optional (≤6 unless one is focal) | Colors lines by group |

| Option | Default | Effect |
|---|---|---|
| `invert` | `[]` | Axis columns to flip so "better" is up on every axis; marked "inverted ↑ better" under the axis |
| `zero` | `[]` | Axis columns whose scale starts at zero (or `true` for every axis); use it for rate and money axes |
| `callout_space` | `0` | Pixels reserved on the right for annotations |

`focus` takes a group (its lines `accent`, the rest `muted`) or a line's label (that line `accent` and named at its right end). Without a focus, groups take the series palette and each is named at its median end.

**Anchors:** each column name (above its header), each line label (at its right end), and each labelled group.

## Layout conventions

- Each axis has its own nice-rounded scale with mono 10px ticks (halo'd so lines don't hide them); headers are sans 12px 600, wrapped to two lines.
- Background lines 1.25px at 55% opacity; focal lines 2.25px `accent`, drawn last so they sit on top.
- Direct labels at the right end, nudged apart with short leaders when they would collide; no legend.
- The chart declares `data-baseline-zero="false"`: axes start at their data minimum, which is honest here because no length is encoded.

## Anti-patterns

- Comparing heights across axes (each axis has its own scale).
- Hundreds of full-strength colored lines: grey them and highlight one group or line.
- Mixing "higher is better" and "lower is better" axes without inverting or labelling.
- An axis order chosen at random: neighbours are the only pairs you can compare, so put related variables side by side.

## Switch to

- Few observations, one shared scale → [dot plot](type-dot-plot.md) or [grouped bar](type-grouped-bar.md).
- Which variables move together → [correlogram](type-correlogram.md).
- A similarity map of observations for a technical audience → [PCA biplot](type-pca.md).
- One profile per entity on a shared 0-based scale → [small multiples](type-small-multiples.md) of bars.
