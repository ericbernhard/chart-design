# Dashboards and KPI tiles

A dashboard here is one page that answers "how did we do?" for one team and one period: a takeaway title, one row of KPI tiles, and up to six chart panels. It renders to a single self-contained HTML file, light or dark, with no scripts.

```bash
python3 scripts/render_dashboard.py dash.json -o dash.html               # light
python3 scripts/render_dashboard.py dash.json -o dash.html --variant all # + dash-dark.html
python3 scripts/self_check.py dash.html && python3 scripts/verify_marks.py dash.html
```

Examples: [`assets/dashboards/sales.json`](../assets/dashboards/sales.json), [`marketing.json`](../assets/dashboards/marketing.json), [`operations.json`](../assets/dashboards/operations.json), rendered as `assets/dashboard-<name>.html`.

---

## Rules

1. **The most important number is the biggest thing on the page.** Mark exactly one tile `"headline": true`. It leads the row, spans two columns, and sets its value in the navy accent at 3rem.
2. **Every number has a comparison.** A tile without "vs something" is trivia. Compare to the plan or target (`attain`), the same period last year, or the prior period, and say which in `label`.
3. **Color says good or bad, never up or down.** Set `good` per metric: churn, CAC, cost per lead, cycle time, response time and DSO are `"down"`. The change line is 14px bold, green (`positive`) or red (`negative`), and always carries ▲/▼ and a sign, so color is never the only signal.
4. **Tiles and panels agree.** A tile and a panel showing the same metric must reconcile: a quarter's rate is the average (or the recomputed ratio) of its months, a total is the sum of the panel's parts, a sparkline ends on the tile's value. Check this by hand before shipping; it is the most common dashboard error.
5. **Six tiles, six panels, at most.** Past that, nobody reads the page. Move extra metrics into a sparkline chart or a second dashboard.
6. **Panels follow every chart rule.** Each panel is an ordinary chart spec: a takeaway title, a source, value axes at zero, 1–2 focal items. When a zero baseline flattens a metric (NRR between 107% and 112%), show its components instead (expansion vs losses) rather than cutting the axis.
7. **Net New + Expansion is one stacked horizontal bar**, not side-by-side columns.

---

## Spec

```json
{
  "title": "Q3 bookings beat plan by 8%, and Net New carried two thirds of it",
  "subtitle": "Sales performance for Q3 2026 against plan and Q3 2025.",
  "eyebrow": "Sales dashboard · Q3 2026",
  "source": "CRM opportunity export, 2026-10-02",
  "period": "Q3 2026",
  "kpis": [
    {"label": "Bookings", "value": 4200000, "format": {"kind": "si", "prefix": "$", "precision": 2},
     "headline": true, "compare": {"value": 3900000, "as": "attain", "label": "of the $3.9M plan"},
     "good": "up", "spark": [2950000, 3100000, 3420000, 3380000, 3650000, 4200000], "note": "Last six quarters"},
    {"label": "Win rate", "value": 0.246, "format": {"kind": "pct", "precision": 1},
     "compare": {"value": 0.218, "as": "pts", "label": "vs Q3 2025"}, "good": "up"}
  ],
  "panels": [
    {"span": 2, "spec": {"type": "stacked-bar", "title": "...", "source": "...", "data": [], "encoding": {}}},
    {"spec_file": "../metrics/win-rate.json"}
  ]
}
```

| Field | Required | Meaning |
|---|---|---|
| `title` | yes | The takeaway for the whole page, with its number |
| `source` | yes | Shown in the page footer; each panel keeps its own source line too |
| `subtitle`, `eyebrow`, `period`, `note` | no | Context line, small caps line above the title, footer extras |
| `kpis` | one of `kpis`/`panels` | Up to 6 tiles (below) |
| `panels` | one of `kpis`/`panels` | Up to 6 chart panels (below) |
| `slug` | no | Prefix for element ids; defaults to the output file name |

### KPI tile

| Field | Meaning |
|---|---|
| `label` | What is measured, in plain words ("Win rate", not "WR%") |
| `value` | The number. Ratios as ratios: `0.246` for 24.6% |
| `format` | Same as chart formats: `"int"`, `"si"`, `"pct"`, `"fixed1"`, or `{"kind", "prefix", "suffix", "precision"}` |
| `compare.value` | The number compared against |
| `compare.as` | `pct` (relative change), `pts` (difference of two ratios, in percentage points), `abs` (difference, in the tile's format), `attain` (value as % of a target) |
| `compare.label` | What it is compared to: "vs Q3 2025", "of the $3.9M plan" |
| `good` | `up` (default), `down`, or `neutral` (change shown in grey) |
| `headline` | `true` on exactly one tile at most |
| `spark` | Optional list of recent values, oldest first, ending on `value` |
| `note` | Optional small line (what the sparkline covers, a definition) |

Use `pts` for rates (win rate, conversion, churn, NRR): a move from 21.8% to 24.6% is "+2.8 pts", not "+12.8%". Use `pct` for counts and money.

### Panel

| Field | Meaning |
|---|---|
| `spec` | An inline chart spec, exactly as for `render.py` |
| `spec_file` | Or a path to a spec file, relative to the dashboard file (a metric playbook spec works as is) |
| `span` | `2` for a full-width panel (rendered at `panel-wide`, 1240×400); default one column (`panel`, 600×360) |

Panels render at the `panel` sizes so their text stays at its designed size inside the two-column grid. A chart that needs more room than 600×360 (many categories, long labels) goes full width with `"span": 2`. Below 900px the grid collapses to one column and each chart scrolls sideways inside its panel rather than shrinking its text.

---

## Checks

`self_check.py` on a dashboard checks every panel's chart against the single-chart contract, plus: a page-level source line, at most one headline tile, unique element ids across panels, and an arrow and sign on every colored change. `verify_marks.py` checks the lie factor in every panel. `scripts/lint-render.py` (repo) measures real text in every panel and fails on KPI text that overflows its tile.

None of them can check rule 4 (tiles and panels agree). Do that yourself.
