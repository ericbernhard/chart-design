# Style Guide

**The single source of truth for colors, typography, and tokens.** Every chart draws from this file. `scripts/render.py` parses the token tables below at render time, so editing a value here (or running [`onboarding.md`](onboarding.md)) re-skins every chart rendered afterwards without touching any type logic.

The shipped skin is a clean business palette for Sales, Marketing and Operations metrics: white paper with `#f8fafc` panels, `#1f2937` ink, slate for everything that isn't the point, one navy accent (`#1b1464`) for the mark that is, green and red only for good and bad change, and a color-blind-safe series palette. Light is the default; the dark skin exists for slides and embeds that need it. One family (Inter) sets everything, with tabular figures for numbers. Flat marks: no gradients, glows or shadows.

---

## Tokens

### Semantic roles

Type references and `SKILL.md` name roles (`accent`), never hex values (`#1b1464`). The parser reads every row whose first cell is a backticked role and whose last two cells are backticked values.

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `paper` | Page and plot background | `#ffffff` | `#0f172a` |
| `paper-2` | Card and panel background | `#f8fafc` | `#1e293b` |
| `ink` | Titles, category labels, primary marks | `#1f2937` | `#f1f5f9` |
| `ink-strong` | Text on accent fills | `#ffffff` | `#0f172a` |
| `muted` | Default (non-focal) marks, tick labels | `#64748b` | `#94a3b8` |
| `soft` | Source line, axis titles, secondary text | `#5b6474` | `#9aa5b8` |
| `rule` | Gridlines | `rgba(31,41,55,0.10)` | `rgba(241,245,249,0.12)` |
| `rule-solid` | Axis baselines, panel borders | `#94a3b8` | `#64748b` |
| `accent` | The focal mark: 1–2 per chart (navy) | `#1b1464` | `#a5b4fc` |
| `accent-tint` | Fill behind an accent-bordered region | `rgba(27,20,100,0.08)` | `rgba(165,180,252,0.14)` |
| `link` | Reference lines, targets, external values | `#b45309` | `#fbbf24` |
| `positive` | Good change: KPI deltas, YoY callouts (green) | `#15803d` | `#4ade80` |
| `negative` | Bad change: KPI deltas, YoY callouts (red) | `#b91c1c` | `#f87171` |

### Contrast contract

Every token clears the threshold for each role it plays, against the background it actually sits on, in both skins. `scripts/verify_palette.py` computes every ratio and fails CI when one falls short.

| Use | Minimum vs. its actual background |
|---|---|
| Regular text (including `soft`, `link`, `accent` used as text) | 4.5:1 |
| Large text (24px+, or 18.7px+ at weight 600+) | 3:1 |
| Essential non-text marks: bars, lines, points, outlines | 3:1 |
| Decorative rules and tints (`rule`, `paper-2`, `accent-tint`) | none, never the only carrier of meaning |

Text placed inside a filled cell (heatmap, treemap, mosaic) picks `ink` or `paper` per cell by relative luminance. The renderer does this; never hand-pick a text color for a generated scale.

### Series palette (categorical)

Picked by search over Tailwind 600/700 (light) and 300/400 (dark) hues: each clears 3:1 as a mark against `paper`, and `scripts/verify_palette.py` confirms every pair (and each against the navy `accent`) stays apart under deuteranopia, protanopia and tritanopia. Navy and indigo are left out on purpose: that hue belongs to `accent`, which marks the focal series. Order matters; series take colors in this order. After changing any value here, run `verify_palette.py`.

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `series-1` | Blue | `#2563eb` | `#60a5fa` |
| `series-2` | Teal | `#0d9488` | `#22d3ee` |
| `series-3` | Orange | `#c2410c` | `#fb923c` |
| `series-4` | Magenta | `#a21caf` | `#f472b6` |
| `series-5` | Olive | `#4d7c0f` | `#a3e635` |
| `series-6` | Stone | `#57534e` | `#a8a29e` |

More than six categories is a design problem, not a palette problem: highlight one or two and grey the rest (`muted`), or split into small multiples.

### Ramps (sequential and diverging)

Comma-separated stops, low → high. Sequential ramps run from near-`paper` to strong, so low values recede in both skins. The diverging midpoint is the skin's neutral; use it only when the data has a true midpoint (zero change, a target, 50%).

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `seq` | Single-hue sequential (navy) | `#f4f5fb,#dcdff0,#bcc0e1,#9599cc,#6e70b4,#4a4a9a,#2f2a7e,#1b1464` | `#172033,#1f2b4d,#2b3a6b,#3d4f8c,#5869ad,#7c8bcb,#a5b1e4,#d3d9f6` |
| `seq-alt` | Perceptual multi-hue sequential (viridis) | `#fde725,#a0da39,#4ac16d,#1fa187,#277f8e,#365c8d,#46327e,#440154` | `#440154,#46327e,#365c8d,#277f8e,#1fa187,#4ac16d,#a0da39,#fde725` |
| `div` | Diverging, true midpoint only (red ↔ navy) | `#b91c1c,#d65a4f,#ec9a8e,#f8d3cd,#f1f5f9,#ccd2ec,#9aa3d6,#5d63ad,#1b1464` | `#f87171,#c25a5a,#8f4a48,#4a3434,#1e293b,#2f3a63,#4c5a9a,#7a88cf,#b4c0f7` |

`seq-alt` (viridis) runs light → dark on the light skin and dark → light on the dark skin, so "more" is always the stronger contrast against paper.

---

## Typography

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `font-title` | Page H1, KPI values and annotation callouts | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` |
| `font-sans` | Category labels, legend, series labels | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` |
| `font-mono` | Ticks, values, eyebrow, source line (numbers role) | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` |

| Slot | Family | Size | Weight | Notes |
|---|---|---|---|---|
| Page title (H1) | `font-title` | clamp(1.5rem → 2.1rem) | 600 (400 if the title font is a serif) | The takeaway, never the topic |
| Dek (subtitle) | `font-sans` | 1rem | 400 | One sentence of context |
| Eyebrow | `font-mono` | 10px | 500, tracked 0.16em, uppercase | `<Chart type> · <period>` |
| Category / series label | `font-sans` | 12px | 600 | Direct labels in place of legends |
| Tick label | `font-mono` | 11px | 400 | `muted`, tabular figures |
| Value label | `font-mono` | 11px | 500 | Focal value in `accent` |
| Axis title | `font-mono` | 10px | 500, tracked 0.12em, uppercase | `soft` |
| Callout | `font-title` (italic only if it is a serif) | 15px | 500 | Annotations only (rule 14) |
| KPI value | `font-title` | 2.25rem (the headline tile 3rem) | 700 | The most important number is the biggest thing on the page |
| KPI change | `font-mono` | 14px | 700 | `positive` / `negative` with ▲/▼ and a sign, never color alone |
| Source line | `font-mono` | 10px | 400 | `soft`, bottom-left inside the SVG |

Numbers take the `font-mono` role with tabular figures, so columns of values align; in this skin that role is Inter, so one family sets the whole page. A profile can point `font-mono` at a true monospace and `font-title` at a serif; the renderer measures each by its kind (sans, serif or mono).

### Font source

Font source: `web`

| Value | What ships | Network |
|---|---|---|
| `web` (default) | One Google Fonts `<link>` for the known web families the font tokens name (Inter, Newsreader, IBM Plex Mono) | One stylesheet request plus font files |
| `system` | No font `<link>`; every stack falls through to platform faces | None |

Use `system` when the user asks for offline output or no Google Fonts (`render.py --system-fonts`). The renderer sizes boxes from a per-family width estimate with 8px of slack, so system faces still fit.

---

## Marks

| Mark | Default | Focal |
|---|---|---|
| Bar / column | `muted` fill at 0.85 | `accent` fill |
| Line | `muted` 1.75px | `accent` 2.5px, direct-labelled at its end |
| Point | `muted` r=4, `paper` 1px halo | `accent` r=5 |
| Area | series color at 0.22 opacity + full-strength top edge | `accent` at 0.28 |
| Gridline | `rule` 1px, horizontal only on value axes | — |
| Baseline (zero) | `rule-solid` 1px | — |
| Reference line / target | `link` 1.25px, dashed `4,3` | — |

- **No shadows, gradients, glows, 3D extrusion or filters.** Borders and position carry structure.
- **Corner radius:** 0 on data marks (a rounded bar end misstates its value); max 6px on panels.
- **Focal rule:** `accent` goes on 1–2 marks or one series. If everything is accented, nothing is.
