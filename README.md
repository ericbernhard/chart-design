<div align="center">

<h1>Chart Design</h1>

**An agent skill that charts Sales, Marketing and Operations metrics in one clean, honest style.<br>A metric playbook, KPI tiles and dashboards, and 52 chart types. Every mark proportional to its value; every value axis starts at zero.**

[![CI](https://img.shields.io/github/actions/workflow/status/ericbernhard/chart-design/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/ericbernhard/chart-design/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-555555?style=flat-square)](LICENSE)

**[Gallery](https://ericbernhard.github.io/chart-design/) · [Changelog](CHANGELOG.md)**

[Install](#install) · [Dashboards](#dashboards) · [Metric playbook](#metric-playbook) · [Chart types](#chart-types) · [Quickstart](#quickstart) · [Honest by construction](#honest-by-construction) · [Match your brand](#match-your-brand) · [Import data](#import-data) · [Export](#export)

<code>npx skills add ericbernhard/chart-design</code>

</div>

<br>

Ask your agent in plain words:

- *"Build a Q3 sales dashboard from this pipeline export."*
- *"How should I show NRR and churn to the board?"*
- *"Chart MQLs by channel, this year against last."*
- *"This win-rate chart starts its axis at 18%. Fix it."*
- *"Chart this CSV and tell me what it shows."*

The agent works out what the metric is, picks the chart from the playbook (or from your data's shape), states its plan (chart, the runner-up it rejected, the takeaway title, the focal item), and writes one `.html` file you can open by double-clicking.

**The look:** white paper and `#f8fafc` panels, `#1f2937` text, slate for everything that isn't the point, one navy accent (`#1b1464`) for what is, green and red only for good and bad change, Inter throughout. No gradients, glows or shadows. Light by default, with a dark variant.

---

## Install

Works with any host that reads Agent Skills, including Claude Code, Cursor, Codex, GitHub Copilot, Qoder, Gemini CLI, Cline, Windsurf and Amp:

```bash
npx skills add ericbernhard/chart-design
```

<details>
<summary><b>Claude Code</b> (plugin marketplace, with slash commands)</summary>

```text
/plugin marketplace add ericbernhard/chart-design
/plugin install chart-design@chart-design
```

Commands: `/import-data`, `/export-chart`, `/profile`, `/doctor`. To get updates automatically: `/plugin` → **Marketplaces** → **chart-design** → **Enable auto-update**.

</details>

<details>
<summary><b>Codex</b></summary>

```bash
codex plugin marketplace add ericbernhard/chart-design
codex plugin add chart-design@chart-design
```

</details>

<details>
<summary><b>GitHub Copilot</b></summary>

```bash
copilot plugin marketplace add ericbernhard/chart-design
copilot plugin install chart-design@chart-design
```

</details>

<details>
<summary><b>Qoder</b></summary>

```bash
git clone https://github.com/ericbernhard/chart-design.git
qoder plugins validate ./chart-design
qoder plugins install ./chart-design
```

</details>

<details>
<summary><b>Claude Desktop</b></summary>

Claude Desktop's skill upload accepts at most 200 files. Build a bounded ZIP from a checkout, then upload it under **Customize → Skills → Upload a skill**:

```bash
python3 scripts/build-claude-skill-zip.py   # → dist/chart-design-claude-skill.zip
```

</details>

**Requirements:** Python 3.9+ (standard library only). PNG export and the visual review step use Playwright: `pip install playwright && python3 -m playwright install chromium`. Run `/doctor` (or `python3 skills/chart-design/scripts/doctor.py`) to check an install.

---

## Dashboards

One page per team and period: a takeaway title, one headline number (the biggest thing on the page), up to five more KPI tiles with their change against plan or last year, then up to six chart panels. Changes are green when they are good and red when they are bad, so churn going down is green, and every change carries ▲/▼ and a sign so color is never the only signal.

<table>
<tr>
<td width="33%" valign="top"><a href="https://ericbernhard.github.io/chart-design/dashboard-sales.html"><img src="skills/chart-design/assets/thumbs/dashboard-sales.png" alt="Sales dashboard" width="100%"></a><br><b>Sales</b><br><sub>bookings vs plan, win rate, deal size, cycle, coverage</sub></td>
<td width="33%" valign="top"><a href="https://ericbernhard.github.io/chart-design/dashboard-marketing.html"><img src="skills/chart-design/assets/thumbs/dashboard-marketing.png" alt="Marketing dashboard" width="100%"></a><br><b>Marketing</b><br><sub>sourced pipeline, MQLs, MQL to SQL, CAC, cost per lead</sub></td>
<td width="33%" valign="top"><a href="https://ericbernhard.github.io/chart-design/dashboard-operations.html"><img src="skills/chart-design/assets/thumbs/dashboard-operations.png" alt="Operations dashboard" width="100%"></a><br><b>Operations</b><br><sub>NRR, GRR, churn, first response, DSO</sub></td>
</tr>
</table>

```bash
python3 skills/chart-design/scripts/render_dashboard.py dash.json -o dash.html --variant all
```

Format and rules: [`references/dashboards.md`](skills/chart-design/references/dashboards.md). A panel can point at any chart spec, including the playbook's.

## Metric playbook

[`references/metrics.md`](skills/chart-design/references/metrics.md) covers about 40 Sales, Marketing and Operations metrics. For each one: the definition and formula, the question it answers, the chart that shows it and why, the usual way it gets charted badly (a truncated win-rate axis, raw counts on a map, an "Other" bar bigger than the leader, averaged rates), how to show it as a KPI tile, and a ready spec in [`assets/metrics/`](skills/chart-design/assets/metrics) to copy and fill with your own numbers.

## Chart types

Fifty-two chart types, grouped by what the data is. Click any chart for its type reference; the [gallery](https://ericbernhard.github.io/chart-design/) has light, dark and full editorial versions of each. Every example uses a Sales, Marketing or Operations metric.

<!-- types:start -->
<table>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-box-plot.md"><img src="skills/chart-design/assets/thumbs/box-plot.png" alt="Box plot" width="100%"></a><br><b>Box plot</b><br><sub>distribution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-density.md"><img src="skills/chart-design/assets/thumbs/density.png" alt="Density plot" width="100%"></a><br><b>Density plot</b><br><sub>distribution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-histogram.md"><img src="skills/chart-design/assets/thumbs/histogram.png" alt="Histogram" width="100%"></a><br><b>Histogram</b><br><sub>distribution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-ridgeline.md"><img src="skills/chart-design/assets/thumbs/ridgeline.png" alt="Ridgeline plot" width="100%"></a><br><b>Ridgeline plot</b><br><sub>distribution</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-strip.md"><img src="skills/chart-design/assets/thumbs/strip.png" alt="Strip plot" width="100%"></a><br><b>Strip plot</b><br><sub>distribution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-violin.md"><img src="skills/chart-design/assets/thumbs/violin.png" alt="Violin plot" width="100%"></a><br><b>Violin plot</b><br><sub>distribution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-density-2d.md"><img src="skills/chart-design/assets/thumbs/density-2d.png" alt="2-D density plot" width="100%"></a><br><b>2-D density plot</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-scatter-3d.md"><img src="skills/chart-design/assets/thumbs/scatter-3d.png" alt="3-D scatter plot" width="100%"></a><br><b>3-D scatter plot</b><br><sub>correlation</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-bubble.md"><img src="skills/chart-design/assets/thumbs/bubble.png" alt="Bubble chart" width="100%"></a><br><b>Bubble chart</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-connected-scatter.md"><img src="skills/chart-design/assets/thumbs/connected-scatter.png" alt="Connected scatter plot" width="100%"></a><br><b>Connected scatter plot</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-correlogram.md"><img src="skills/chart-design/assets/thumbs/correlogram.png" alt="Correlogram" width="100%"></a><br><b>Correlogram</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-heatmap.md"><img src="skills/chart-design/assets/thumbs/heatmap.png" alt="Heatmap" width="100%"></a><br><b>Heatmap</b><br><sub>correlation</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-hexbin.md"><img src="skills/chart-design/assets/thumbs/hexbin.png" alt="Hexbin plot" width="100%"></a><br><b>Hexbin plot</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-pca.md"><img src="skills/chart-design/assets/thumbs/pca.png" alt="PCA biplot" width="100%"></a><br><b>PCA biplot</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-parallel-coordinates.md"><img src="skills/chart-design/assets/thumbs/parallel-coordinates.png" alt="Parallel coordinates" width="100%"></a><br><b>Parallel coordinates</b><br><sub>correlation</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-scatter.md"><img src="skills/chart-design/assets/thumbs/scatter.png" alt="Scatter plot" width="100%"></a><br><b>Scatter plot</b><br><sub>correlation</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-bar.md"><img src="skills/chart-design/assets/thumbs/bar.png" alt="Bar chart" width="100%"></a><br><b>Bar chart</b><br><sub>ranking</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-bullet.md"><img src="skills/chart-design/assets/thumbs/bullet.png" alt="Bullet graph" width="100%"></a><br><b>Bullet graph</b><br><sub>ranking</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-circular-bar.md"><img src="skills/chart-design/assets/thumbs/circular-bar.png" alt="Circular barplot" width="100%"></a><br><b>Circular barplot</b><br><sub>ranking</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-dot-plot.md"><img src="skills/chart-design/assets/thumbs/dot-plot.png" alt="Dot plot" width="100%"></a><br><b>Dot plot</b><br><sub>ranking</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-grouped-bar.md"><img src="skills/chart-design/assets/thumbs/grouped-bar.png" alt="Grouped bar chart" width="100%"></a><br><b>Grouped bar chart</b><br><sub>ranking</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-lollipop.md"><img src="skills/chart-design/assets/thumbs/lollipop.png" alt="Lollipop chart" width="100%"></a><br><b>Lollipop chart</b><br><sub>ranking</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-radar.md"><img src="skills/chart-design/assets/thumbs/radar.png" alt="Radar chart" width="100%"></a><br><b>Radar chart</b><br><sub>ranking</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-mosaic.md"><img src="skills/chart-design/assets/thumbs/mosaic.png" alt="Mosaic plot" width="100%"></a><br><b>Mosaic plot</b><br><sub>part-to-whole</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-percent-stacked-bar.md"><img src="skills/chart-design/assets/thumbs/percent-stacked-bar.png" alt="Percent stacked bar chart" width="100%"></a><br><b>Percent stacked bar chart</b><br><sub>part-to-whole</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-pie.md"><img src="skills/chart-design/assets/thumbs/pie.png" alt="Pie chart" width="100%"></a><br><b>Pie chart</b><br><sub>part-to-whole</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-stacked-bar.md"><img src="skills/chart-design/assets/thumbs/stacked-bar.png" alt="Stacked bar chart" width="100%"></a><br><b>Stacked bar chart</b><br><sub>part-to-whole</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-area.md"><img src="skills/chart-design/assets/thumbs/area.png" alt="Area chart" width="100%"></a><br><b>Area chart</b><br><sub>evolution</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-line.md"><img src="skills/chart-design/assets/thumbs/line.png" alt="Line chart" width="100%"></a><br><b>Line chart</b><br><sub>evolution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-multi-line.md"><img src="skills/chart-design/assets/thumbs/multi-line.png" alt="Multi-line chart" width="100%"></a><br><b>Multi-line chart</b><br><sub>evolution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-percent-stacked-area.md"><img src="skills/chart-design/assets/thumbs/percent-stacked-area.png" alt="Percent stacked area chart" width="100%"></a><br><b>Percent stacked area chart</b><br><sub>evolution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-slope.md"><img src="skills/chart-design/assets/thumbs/slope.png" alt="Slope chart" width="100%"></a><br><b>Slope chart</b><br><sub>evolution</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-small-multiples.md"><img src="skills/chart-design/assets/thumbs/small-multiples.png" alt="Small multiples" width="100%"></a><br><b>Small multiples</b><br><sub>evolution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-sparkline.md"><img src="skills/chart-design/assets/thumbs/sparkline.png" alt="Sparkline table" width="100%"></a><br><b>Sparkline table</b><br><sub>evolution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-stacked-area.md"><img src="skills/chart-design/assets/thumbs/stacked-area.png" alt="Stacked area chart" width="100%"></a><br><b>Stacked area chart</b><br><sub>evolution</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-streamgraph.md"><img src="skills/chart-design/assets/thumbs/streamgraph.png" alt="Streamgraph" width="100%"></a><br><b>Streamgraph</b><br><sub>evolution</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-dendrogram.md"><img src="skills/chart-design/assets/thumbs/dendrogram.png" alt="Dendrogram" width="100%"></a><br><b>Dendrogram</b><br><sub>hierarchy</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-icicle.md"><img src="skills/chart-design/assets/thumbs/icicle.png" alt="Icicle chart" width="100%"></a><br><b>Icicle chart</b><br><sub>hierarchy</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-sunburst.md"><img src="skills/chart-design/assets/thumbs/sunburst.png" alt="Sunburst" width="100%"></a><br><b>Sunburst</b><br><sub>hierarchy</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-treemap.md"><img src="skills/chart-design/assets/thumbs/treemap.png" alt="Treemap" width="100%"></a><br><b>Treemap</b><br><sub>hierarchy</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-adjacency-matrix.md"><img src="skills/chart-design/assets/thumbs/adjacency-matrix.png" alt="Adjacency matrix" width="100%"></a><br><b>Adjacency matrix</b><br><sub>network</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-arc-diagram.md"><img src="skills/chart-design/assets/thumbs/arc-diagram.png" alt="Arc diagram" width="100%"></a><br><b>Arc diagram</b><br><sub>network</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-chord.md"><img src="skills/chart-design/assets/thumbs/chord.png" alt="Chord diagram" width="100%"></a><br><b>Chord diagram</b><br><sub>network</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-network.md"><img src="skills/chart-design/assets/thumbs/network.png" alt="Network graph" width="100%"></a><br><b>Network graph</b><br><sub>network</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-sankey.md"><img src="skills/chart-design/assets/thumbs/sankey.png" alt="Sankey diagram" width="100%"></a><br><b>Sankey diagram</b><br><sub>flow</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-bubble-map.md"><img src="skills/chart-design/assets/thumbs/bubble-map.png" alt="Bubble map" width="100%"></a><br><b>Bubble map</b><br><sub>map</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-cartogram.md"><img src="skills/chart-design/assets/thumbs/cartogram.png" alt="Cartogram" width="100%"></a><br><b>Cartogram</b><br><sub>map</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-choropleth.md"><img src="skills/chart-design/assets/thumbs/choropleth.png" alt="Choropleth map" width="100%"></a><br><b>Choropleth map</b><br><sub>map</sub></td></tr>
<tr><td width="25%" valign="top"><a href="skills/chart-design/references/type-connection-map.md"><img src="skills/chart-design/assets/thumbs/connection-map.png" alt="Connection map" width="100%"></a><br><b>Connection map</b><br><sub>map</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-hexbin-map.md"><img src="skills/chart-design/assets/thumbs/hexbin-map.png" alt="Hexbin map" width="100%"></a><br><b>Hexbin map</b><br><sub>map</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-funnel.md"><img src="skills/chart-design/assets/thumbs/funnel.png" alt="Funnel chart" width="100%"></a><br><b>Funnel chart</b><br><sub>process</sub></td><td width="25%" valign="top"><a href="skills/chart-design/references/type-gantt.md"><img src="skills/chart-design/assets/thumbs/gantt.png" alt="Gantt chart" width="100%"></a><br><b>Gantt chart</b><br><sub>process</sub></td></tr>
</table>
<!-- types:end -->

Types the underlying principles say to use rarely (pie beyond four slices, radar, 3D scatter, PCA for general audiences, bubble for precise reads) ship anyway, each with a **When this chart is allowed** section that names the better alternative.

---

## Quickstart

```text
You:   Chart win rate by segment from closed_deals.csv.
Agent: Plan: bar chart, sorted (one rate per category; a pie rejected, since these aren't shares of a whole).
       Title: "Enterprise wins one deal in three, twice the SMB rate". Focal: Enterprise. Axis from 0%.
       → win-rate.html  (self_check ✓, verify_marks ✓, preview reviewed)
```

Under the hood the agent writes a JSON spec and renders it:

```json
{
  "type": "bar",
  "title": "Enterprise wins one deal in three, twice the SMB rate",
  "source": "CRM closed opportunities, FY2026",
  "data_file": "win_rate.csv",
  "encoding": {"x": "segment", "y": "win_rate"},
  "format": "pct",
  "focus": ["Enterprise"],
  "annotations": [{"target": "Enterprise", "text": "Solutions engineers joined every Enterprise deal from Q2"}]
}
```

```bash
python3 skills/chart-design/scripts/render.py chart.json -o chart.html --variant all
```

You write the decisions; the renderer computes every coordinate. Each chart ships in three variants: **minimal light**, **minimal dark**, and **full editorial** (title, dek, chart, and three note cards: how to read it, why this chart, what to watch for).

---

## Honest by construction

The skill is distilled from twelve practitioners (Tufte, Cleveland, Robbins, Knaflic, Few, Yau, Bostock, McCandless, Lupi, Thorp, Kriebel, Flourish) into [20 ordered rules](skills/chart-design/SKILL.md#2-the-20-rules-apply-in-order-earlier-rules-win). The ones that can be checked mechanically are:

| Rule | Enforced by |
|---|---|
| Bar axes start at zero (rule 9) | The renderer forces zero into every length scale; `verify_marks.py` fails a length-encoded chart that doesn't declare it. Line and area charts of money, rates and retention start at zero too; when that flattens the line, the playbook shows the components instead |
| Good and bad, never color alone | KPI changes carry ▲/▼ and a sign; `self_check.py` fails a colored change without them |
| Lie factor ≈ 1.0 (rule 10) | `verify_marks.py` re-measures every bar's length, bubble's area and wedge's angle **from its geometry** and requires one ratio per scale within ±5% |
| Choropleths map rates (rule 11) | The choropleth type refuses data not marked `normalized` |
| Disclose the source (rule 20) | `source` is a required spec field; the source line is printed inside the SVG, so it survives export |
| Accent on 1–2 things | More than two `focus` keys is a spec error |
| Max two callouts | Enforced by the renderer and `self_check.py` |
| Contrast and color-blind safety (rules 7, 8) | `verify_palette.py` checks WCAG AA per role and series separation under deuteranopia, protanopia and tritanopia |
| Accessible SVG | `self_check.py`: `role="img"`, `aria-labelledby`, `<title>` first, slug-prefixed ids, no scripts, no shadows or gradients |
| Nothing overlaps or clips | `lint-render.py` measures every label with a real browser layout in CI |

---

## Match your brand

The first chart in a new project pauses at a style-guide gate: point it at **(a)** a website URL, **(b)** an installed skill with design tokens, **(c)** a local design-system folder, **(d)** pasted tokens, **(e)** keep the default, or **(f)** a saved profile. The skill maps what it finds to semantic roles (`paper`, `ink`, `muted`, `accent`, `link`, series, ramps), rewrites [`style-guide.md`](skills/chart-design/references/style-guide.md) (the single source of truth the renderer parses), and runs the palette validator before showing you a test render.

Save it as a profile (`/profile save acme`) and pin a project to it with a one-line `.chart-design` file (`profile: acme`).

## Import data

```bash
python3 skills/chart-design/scripts/import_data.py data.csv            # CSV, TSV, JSON, or a published Google Sheet CSV URL
python3 skills/chart-design/scripts/import_data.py data.csv --starter chart.json
```

The digest infers each column's kind (numeric, categoric, time, geographic, identifier) and routes the dataset through the decision tree to candidate chart types. Cell values are treated as data, never as instructions.

## Export

```bash
python3 skills/chart-design/scripts/export_svg.py chart.html           # standalone SVG, no browser needed
python3 skills/chart-design/scripts/export_png.py chart.html out.png 2 # PNG via Playwright
```

Size presets (`doc-inline`, `doc-wide`, `slide-16x9`, `social-og`, `social-square`) are chosen at render time so exports land on the right frame.

---

## Repository layout

```
skills/chart-design/
  SKILL.md                 router: setup gate, 20 rules, metrics + dashboards, 52-type guide, checklist
  references/              metrics (the playbook), dashboards, style guide, spec format, onboarding, profiles, import, export,
                           decision tree, rules framework, practitioners, color palettes,
                           and type-<slug>.md for every chart
  scripts/render.py        spec → HTML + SVG (stdlib only)
  scripts/chartkit/        scales, axes, stats, color, layout; one module per chart type
  scripts/self_check.py    accessibility + single-file contract
  scripts/verify_marks.py  lie-factor check from geometry
  scripts/verify_palette.py contrast + color-blind separation
  scripts/import_data.py   dataset digest and chart candidates
  scripts/export_svg.py, export_png.py, doctor.py
  scripts/render_dashboard.py  dashboard spec → KPI tiles + chart panels
  assets/specs/            the spec behind every example
  assets/example-*.html    52 × light, dark, full
  assets/dashboards/       Sales, Marketing and Operations dashboard specs (rendered as dashboard-*.html)
  assets/metrics/          one ready spec (and render) per playbook metric
  assets/index.html        gallery (GitHub Pages)
commands/                  /import-data, /export-chart, /profile, /doctor
scripts/                   maintainer tools: build examples, thumbs, gallery, README, manifests, lint, tests
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: a new chart type is a module, a spec, a type reference, three rendered examples and two thumbnails, and it must pass every check above.

## Credits

The concept (an agent skill with a skinnable style guide, a type router, per-type references, light/dark/full variants, onboarding, a gallery, and import/export commands) follows [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design), which does this for diagrams. Chart Design applies the same idea to data visualization; its code and content are its own. US state geometry: [us-atlas](https://github.com/topojson/us-atlas) (ISC), from US Census Bureau cartographic boundaries; see [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## License

[MIT](LICENSE)
