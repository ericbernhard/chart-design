# Spec format

A chart is a JSON spec. `scripts/render.py` turns it into one self-contained `.html` file with inline SVG. You write the decisions (type, takeaway title, focal item, annotations); the renderer computes every coordinate, so marks stay proportional to the data.

```json
{
  "type": "bar",
  "title": "Support tickets fell fastest in the self-serve tier",
  "subtitle": "Median monthly tickets per 100 accounts, by plan tier, Q3.",
  "source": "Helpdesk export, 2026-10-01",
  "units": "tickets per 100 accounts",
  "period": "Q3 2026",
  "data": [{"tier": "Enterprise", "tickets": 42}, {"tier": "Self-serve", "tickets": 8}],
  "encoding": {"x": "tier", "y": "tickets"},
  "focus": ["Self-serve"],
  "annotations": [{"target": "Self-serve", "text": "Down from 23 after in-app guides shipped"}],
  "options": {"sort": "desc"},
  "format": {"kind": "int"},
  "size": "doc-inline"
}
```

## Fields

| Field | Required | Meaning |
|---|---|---|
| `type` | yes | One of the 52 slugs (`render.py --list`) |
| `title` | yes | **The takeaway, not the topic** (rule 5). "Sales fell 14% in Q3", never "Quarterly sales". Becomes the H1 and the SVG `<title>` (first 60 chars, or `svg_title`). |
| `source` | yes | Where the data came from (rule 20). Use "Illustrative data" for made-up numbers; never imply a real source you don't have. |
| `data` / `data_file` | yes | Inline rows (list of objects), or a CSV/TSV/JSON path relative to the spec. Some types take a nested object instead; their type reference says so. |
| `encoding` | per type | Maps channels (`x`, `y`, `series`, `size`, `group`, …) to column names. Each type reference lists its channels. |
| `subtitle` | no | One sentence of context: what is measured, over what population and period. |
| `units`, `period` | no | Printed in the source line (rule 20). |
| `note` | no | Short right-aligned note in the source band (e.g. `n = 1,204`). |
| `focus` | no | 1–2 keys drawn in `accent`. Everything else is `muted`. More than 2 is rejected. |
| `annotations` | no | Up to 2 callouts: `{"target": <key>, "text": "...", "dx": 28, "dy": -36, "width": 210}`. `target` must be a key the type anchors (a category, a date, a node id). Annotate the why, not the what (rule 14). |
| `options` | no | Type-specific switches (sort, orientation, bins, …). |
| `format` | no | Number format for ticks and labels: `"int"`, `"si"`, `"pct"` (values are ratios), `"fixed1"`, or `{"kind": "si", "prefix": "$", "precision": 1}`. Default `auto`. |
| `size` | no | `doc-inline` 960×540 (default) · `doc-wide` 1200×600 · `doc-tall` 960×720 · `slide-16x9` 1280×720 · `social-og` 1200×630 · `social-square` 1080×1080 · `square` 760×760 · `panel` 600×360 and `panel-wide` 1240×400 (dashboard panels; set by `render_dashboard.py`) |
| `eyebrow` | no | Overrides "`<Type name>` · Chart Design". |
| `notes` | no | Full-variant cards: `{"read": "...", "why": "...", "watch": "..."}`. Defaults come from the type. |
| `description` | no | The SVG `<desc>`: one sentence about the content. |

## Rendering

```bash
python3 scripts/render.py chart.json -o chart.html                 # minimal light
python3 scripts/render.py chart.json -o chart.html --variant dark
python3 scripts/render.py chart.json -o chart.html --variant full  # editorial page with notes
python3 scripts/render.py chart.json -o chart.html --variant all   # all three
python3 scripts/render.py chart.json --system-fonts                 # no network
```

Errors are specific and name the field to fix (`encoding.y = 'revenue' is not a column (have: month, mrr)`). Exit code 2 on a spec error.

## Checks after rendering

```bash
python3 scripts/self_check.py chart.html     # accessibility + single-file contract
python3 scripts/verify_marks.py chart.html   # lie factor: every bar/area/angle ∝ its value
python3 scripts/export_png.py chart.html /tmp/preview.png 1   # render and look
```
