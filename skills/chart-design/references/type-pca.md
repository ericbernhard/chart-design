# PCA biplot

**Best for:** showing which observations are alike across 4–10 numeric variables, and which variables drive the difference, for a technical audience: accounts across usage metrics, reps across scorecard measures.

**Decision-tree route:** NUMERIC → more than three numeric variables, not ordered → *PCA*.
**Encoding:** position on the first two principal components (equal pixels per unit on both axes); arrows show each variable's loading.
**Example:** [`assets/example-pca.html`](../assets/example-pca.html) · [dark](../assets/example-pca-dark.html) · [full](../assets/example-pca-full.html)

## When this chart is allowed

> Types the skill says to use rarely (pie beyond 4 slices, radar, 3D scatter, **PCA for general audiences**, bubble for precise reads) ship anyway, each with a **When this chart is allowed** section naming the better alternative. — `SKILL.md`

> **J1. Identify the audience and the decision being made before choosing a chart.** … **J3. Analytical/EDA workspace:** small multiples, dense, log scales allowed, dot plots, trellis. — `rules-framework.md`

Use it when the audience knows what a principal component is (analysts, data science, research review) and the question is "which observations are alike, and along what?" Always report the variance each axis explains (the renderer prints it in the axis titles). For executives or general readers, show the two or three original variables that matter instead: a [scatter](type-scatter.md) of the two strongest, [parallel coordinates](type-parallel-coordinates.md) with one group highlighted, or a [correlogram](type-correlogram.md) to explain which variables travel together.

## Spec

```json
{
  "type": "pca",
  "title": "Usage separates the three segments, and one SMB account already works like Enterprise",
  "source": "Illustrative data",
  "data": [{"account": "Acct 2078", "segment": "SMB", "Seats": 22, "Integrations": 5, "API calls (k/day)": 21.0, "Features used": 15, "Logins per user": 3.1, "Tickets per 10 seats": 0.9}, {"account": "Acct 2013", "segment": "SMB", "Seats": 13, "Integrations": 1, "API calls (k/day)": 0.2, "Features used": 6, "Logins per user": 3.7, "Tickets per 10 seats": 1.9}],
  "encoding": {"label": "account", "group": "segment", "columns": ["Seats", "Integrations", "API calls (k/day)", "Features used", "Logins per user", "Tickets per 10 seats"]},
  "focus": ["Acct 2078"],
  "options": {"pc_format": "fixed1"}
}
```

Data is wide: one row per observation (at least 10; 30–60 is typical), one column per variable. Variables are standardized before PCA, so units don't matter.

| Channel | Column type | Meaning |
|---|---|---|
| `columns` | list of 3–12 numeric columns | The variables; default is every numeric column except `label`/`group` |
| `label` | any, optional | Observation name (tooltips, focus, anchors) |
| `group` | categoric, optional (≤6 unless one is focal) | Colors points by the series palette and labels each group directly |

| Option | Default | Effect |
|---|---|---|
| `loadings` | `true` | Draw variable arrows (`ink` color, so they never share a hue with a group) from the origin |
| `pc_format` | auto | Number format for the component ticks |

`focus` takes an observation label (that point turns `accent`, r=5.5, and is labelled) or a group name (that group `accent`, the rest `muted`).

**Anchors:** each observation label (at its point), each variable (at its arrowhead), and each group name (at its label).

## Layout conventions

- Axis titles read `PC1 · 74% of variance` / `PC2 · 15% of variance`; zero lines in `rule-solid`, gridlines in `rule`.
- Both axes share one pixels-per-unit scale, so distances on the map are comparable in every direction.
- Loading arrows are scaled together so the longest reaches about 85% of the score range; their labels are nudged apart when arrows point the same way.
- Group names sit beyond each group's centroid, away from the origin, with a `paper` halo.

## Anti-patterns

- Unlabelled axes, or axes without the explained variance.
- Naming a component ("engagement") without checking the arrows.
- Running PCA on a handful of rows, or on variables that never vary (both raise a `SpecError`).
- Showing it to an audience that will read the axes as real units.

## Switch to

- Non-technical audience → [scatter](type-scatter.md) of the two most important variables, or [parallel coordinates](type-parallel-coordinates.md).
- Which variables relate → [correlogram](type-correlogram.md).
- Discrete clusters are the message → [dendrogram](type-dendrogram.md).
