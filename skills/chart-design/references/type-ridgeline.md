# Ridgeline plot

**Best for:** how a distribution shifts across many ordered groups (months, age bands, cohorts, releases): a center that drifts, a spread that widens.

**Decision-tree route:** NUMERIC → more than three numeric variables, not ordered → *Ridge line*; CATEGORIC AND NUMERIC → one numeric + one categoric with many groups.
**Encoding:** position on a shared value axis (Cleveland rank 1) plus ridge height for relative frequency.
**Example:** [`assets/example-ridgeline.html`](../assets/example-ridgeline.html) · [dark](../assets/example-ridgeline-dark.html) · [full](../assets/example-ridgeline-full.html)

## Spec

```json
{
  "type": "ridgeline",
  "title": "Webinar leads reach sales in a median 3.5 days; content leads take three weeks",
  "source": "Illustrative data",
  "data": [{"channel": "Webinars", "days": 4.2}, {"channel": "Content", "days": 30.2}],
  "encoding": {"x": "days", "group": "channel"},
  "focus": ["Content"],
  "options": {"domain": [0, null], "sort": "median-asc", "x_title": "Days from MQL to SQL"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `x` | numeric | One row per observation |
| `group` | categoric (≥3 groups, ≥5 values each) | One ridge per group, top to bottom in order |

| Option | Default | Effect |
|---|---|---|
| `overlap` | `1.8` | Ridge height as a multiple of the row pitch (0.5–4); above 1, peaks rise into the row behind |
| `bw_adjust` | `1` | Multiplier on Silverman's bandwidth |
| `domain` | axis range | `[min, max]`, either `null`: clips impossible values |
| `sort` | `"none"` | `"median-desc"`, `"median-asc"`, or `"none"` (keep time order) |
| `order` | first appearance | Explicit row order |
| `x_title` | — | Value-axis title |

Default size is `doc-tall` (960×720).

**Anchors:** each group (its peak), `"<group> p90"` (on the ridge at the 90th percentile).

## Layout conventions

- All ridges share one height scale, so a tall ridge is a concentrated group and a flat one a spread-out group.
- Drawn back to front with an opaque `paper` underfill, so a lower ridge cleanly occludes the one behind.
- Group labels at the left, on each ridge's baseline; a dashed median tick under each ridge; the focal ridge in `accent` with its median printed.
- Vertical gridlines on the shared axis show through between ridges.

## Anti-patterns

- Random row order: the drift is the message, so order by time or rank.
- Per-ridge height normalization presented as comparable.
- So much overlap that peaks hide the rows behind them.
- Fewer than three groups: use [density](type-density.md).

## Switch to

- Two or three groups → [density](type-density.md).
- Summary statistics per group are enough → [box plot](type-box-plot.md).
- Shape per group with exact medians side by side → [violin](type-violin.md).
- The groups are independent series over time → [small multiples](type-small-multiples.md).
