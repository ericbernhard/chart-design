# Radar chart

**Best for:** comparing the overall shape of one to three profiles across a handful of attributes that share one 0-based scale (a product scorecard, a skills profile), for an audience that already reads profiles this way.

**Decision-tree route:** CATEGORIC → several categoric variables → *Radar*, then overridden by §4 in almost every case.
**Encoding:** position along radial axes from a zero center; polygon area and shape are incidental and depend on spoke order (angle/area, Cleveland ranks 4–5).
**Example:** [`assets/example-radar.html`](../assets/example-radar.html) · [dark](../assets/example-radar-dark.html) · [full](../assets/example-radar-full.html)

## When this chart is allowed

> **Radar / spider charts.** Tempting and almost always wrong. They use angle and area (ranks 4 and 5), the axes are arbitrarily ordered, and the polygon shape implies relationships between adjacent variables that don't exist. A small-multiple of bar charts (one per variable) is almost always clearer. — `decision-tree.md` §4

Use it only when all of these hold: every spoke uses the same unit and a true zero (scores out of 10, percentiles); there are 1–3 profiles (the renderer rejects more than 4); the audience expects this form; and the overall profile shape, not a single comparison, is the message. Otherwise use a [grouped bar](type-grouped-bar.md) (attributes as categories, profiles as series), a [dot plot](type-dot-plot.md) with one series per profile, or [parallel coordinates](type-parallel-coordinates.md) for many profiles.

## Spec

```json
{
  "type": "radar",
  "title": "Our newest account executive out-prospects the team but trails it on negotiation",
  "source": "Illustrative data",
  "data": [{"rep": "Team average", "Discovery": 3.9, "Demo": 4.0, "Objection handling": 3.6},
           {"rep": "Jordan P.", "Discovery": 4.1, "Demo": 3.8, "Objection handling": 3.0}],
  "encoding": {"series": "rep", "axes": ["Discovery", "Demo", "Objection handling"]},
  "focus": ["Jordan P."],
  "options": {"max": 5}
}
```

Data is wide: one row per profile, one column per attribute.

| Channel | Column type | Meaning |
|---|---|---|
| `series` | categoric | Profile name (1–4 rows, must not repeat) |
| `axes` | list of 3–10 numeric columns, ≥ 0 | One spoke each, in this order, clockwise from 12 o'clock |

| Option | Default | Effect |
|---|---|---|
| `max` | data max | Outer ring value (set it to the scale's true maximum, e.g. 10) |

**Anchors:** each attribute name (at its spoke label), each profile name (at its direct label), and `profile|attribute` at each vertex.

## Layout conventions

- Shared linear scale from zero at the center; concentric grid polygons in `rule`, spokes in `rule-solid`; ring values (mono 10px, `soft`) sit on the grid edge between the last and first spokes, clear of the vertices.
- The focal profile is a 2.5px `accent` outline with an `accent` fill at 14% opacity, drawn on top; others are 1.75px `muted` outlines with no fill. Without a focus, profiles take the series palette.
- Profiles are labelled directly on the spoke where each stands furthest from the others; no legend.
- Vertex dots carry the exact score as a tooltip.

## Anti-patterns

- Mixed units or scales across spokes (revenue next to NPS): the shape is then meaningless.
- More than three profiles: overlapping polygons are unreadable.
- Reading polygon area as a total score: reorder the spokes and the area changes.
- Negative values or a non-zero center.

## Switch to

- Attribute-by-attribute comparison → [grouped bar](type-grouped-bar.md) or [dot plot](type-dot-plot.md).
- Many profiles across many variables → [parallel coordinates](type-parallel-coordinates.md) or [heatmap](type-heatmap.md).
- One profile per panel → [small multiples](type-small-multiples.md) of bars.
