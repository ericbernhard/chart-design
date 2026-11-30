# Sunburst

**Best for:** how a whole breaks down through two or three levels when the top-level split is the headline: tickets by topic and subtopic, revenue by region and product.

**Decision-tree route:** RELATIONAL → value for nodes → *Sunburst*.
**Encoding:** angle (rank 4) in concentric rings by depth; each arc's sweep ∝ its share of the whole. `verify_marks.py` checks each ring's sweeps ∝ value and ≤ 360°.
**Example:** [`assets/example-sunburst.html`](../assets/example-sunburst.html) · [dark](../assets/example-sunburst-dark.html) · [full](../assets/example-sunburst-full.html)

## Spec

```json
{
  "type": "sunburst",
  "title": "One webinar series brought in more leads than all of paid social",
  "source": "Illustrative data",
  "data": {"name": "All leads", "children": [
    {"name": "Webinars", "children": [{"name": "AI playbook", "value": 1950}]},
    {"name": "Paid search", "children": [{"name": "Category", "value": 2300}]}]},
  "focus": ["Webinars / AI playbook"],
  "format": "si",
  "options": {"sort": "none"}
}
```

Same data shapes as the [treemap](type-treemap.md): nested `{name, children, value}` or rows with `encoding.levels` + `encoding.value`.

| Channel | Column type | Meaning |
|---|---|---|
| `levels` (rows form) | list of categoric columns | Hierarchy path, outermost first |
| `value` | numeric ≥ 0 | Leaf value; parents are the sum of their children |

| Option | Default | Effect |
|---|---|---|
| `sort` | `"desc"` | Sibling order clockwise from 12 o'clock |
| `hole` | `0.26` | Center hole as a share of the radius; holds the total and root name |
| `callout_width` | `230` | Right gutter reserved when annotations exist |

**Anchors:** every node by name and `"Parent / Name"`, on the arc's outer edge (so a leader never crosses the arc's own label); the root name at the center.

## Layout conventions

- Starts at 12 o'clock, clockwise, largest first. No pad angles: 1.25px paper strokes separate arcs so sweeps stay exact.
- Ring 1 takes the series palette (≤ 6); deeper rings lighten the same hue. The focal node is `accent`, its descendants a lighter `accent`.
- Labels are placed only where they fit: horizontal name + share inside the arc, else the name alone, else a radial name along a thin arc; the rest live in tooltips.
- Center: the total (mono) and root name.

## Anti-patterns

- Four or more rings: outer arcs get far more area than inner ones for the same value, so depth looks inflated.
- Comparing arcs in different rings or far apart: angle is rank 4.
- Using it for a single level: that's a [pie](type-pie.md), with all its limits.

## Switch to

- Values must be compared → [icicle](type-icicle.md) (same data as straight bars).
- Many leaves, two levels → [treemap](type-treemap.md).
- Structure without values → [dendrogram](type-dendrogram.md).
