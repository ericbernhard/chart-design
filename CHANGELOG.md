# Changelog

## 2.0.0 — 2026-11-30

Chart Design is now aimed at Sales, Marketing and Operations metrics.

- **New default style.** White paper with `#f8fafc` panels, `#1f2937` ink, slate for non-focal marks, a navy accent (`#1b1464`), Inter throughout with tabular figures. New `positive` and `negative` tokens (green, red) for good and bad change. New color-blind-safe series palette, checked against the navy accent. Profiles made for 1.x need the two new token rows.
- **Dashboards.** `render_dashboard.py` renders a dashboard spec to one HTML page: a takeaway title, up to six KPI tiles (one headline; each with its change vs plan, last year or prior period, green or red by whether the change is good, always with ▲/▼ and a sign), and up to six chart panels at new `panel` and `panel-wide` sizes. Sales, Marketing and Operations examples ship in `assets/dashboards/`. See `references/dashboards.md`.
- **Metric playbook.** `references/metrics.md` maps about 40 business metrics to their chart, with definitions, the common way each gets charted badly, KPI tile settings, and a ready spec per metric in `assets/metrics/`.
- **Examples.** All 52 chart-type examples now show made-up Sales, Marketing or Operations data.
- **Checks.** `self_check.py`, `verify_marks.py` and `lint-render.py` check every panel of a dashboard; `self_check.py` also fails a colored KPI change with no arrow and sign, a missing page source, duplicate ids or two headline tiles. `lint-render.py` fails KPI text that overflows its tile. `verify_palette.py` checks `positive` and `negative` as text.
- **Fixes.** The grouped bar now reserves room for its legend (it could overlap the axis labels). The page fonts link loads only the web families the style guide names. Callouts are measured in the title font's real kind (sans, serif or mono).

## 1.0.0 — 2026-11-27

First release.

- 52 chart types across distribution, correlation, ranking, part-to-whole, evolution, hierarchy, network, flow, map and process, each with a type reference, a spec, and light, dark and full editorial examples.
- `render.py`: JSON spec → one self-contained HTML + SVG file, stdlib only.
- Honesty checks: `verify_marks.py` (lie factor from geometry, zero baselines), `verify_palette.py` (WCAG contrast per role, color-blind series separation), `self_check.py` (accessible SVG and single-file contract), `lint-render.py` (no overlapping or clipped text, real browser metrics).
- Style-guide gate with onboarding from a URL, skill, folder or pasted tokens; named profiles and `.chart-design` project markers.
- `import_data.py`: CSV, TSV, JSON and published Google Sheets → column kinds, candidate charts, starter spec.
- SVG and PNG export; gallery on GitHub Pages; manifests for Claude Code, Codex, Copilot, Factory and Qoder.
