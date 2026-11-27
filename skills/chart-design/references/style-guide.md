# Style Guide

**The single source of truth for colors, typography, and tokens.** Every chart draws from this file. `scripts/render.py` parses the token tables below at render time, so editing a value here (or running [`onboarding.md`](onboarding.md)) re-skins every chart rendered afterwards without touching any type logic.

The shipped skin is a neutral editorial palette: warm off-white paper, near-black ink, slate muted, one burnt-orange accent, and a color-blind-safe series palette derived from Okabe-Ito.

---

## Tokens

### Semantic roles

Type references and `SKILL.md` name roles (`accent`), never hex values (`#c2410c`). The parser reads every row whose first cell is a backticked role and whose last two cells are backticked values.

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `paper` | Page and plot background | `#fcfcfb` | `#16181b` |
| `paper-2` | Card and panel background | `#f3f3f1` | `#202329` |
| `ink` | Titles, category labels, primary marks | `#1f2328` | `#eceef0` |
| `ink-strong` | Text on accent fills | `#111111` | `#111111` |
| `muted` | Default (non-focal) marks, tick labels | `#4a5260` | `#b4bac3` |
| `soft` | Source line, axis titles, secondary text | `#5b6370` | `#9aa1ab` |
| `rule` | Gridlines | `rgba(31,35,40,0.10)` | `rgba(236,238,240,0.12)` |
| `rule-solid` | Axis baselines, panel borders | `#9aa0a8` | `#5c636d` |
| `accent` | The focal mark: 1–2 per chart | `#c2410c` | `#fb8c52` |
| `accent-tint` | Fill behind an accent-bordered region | `rgba(194,65,12,0.10)` | `rgba(251,140,82,0.14)` |
| `link` | Reference lines, targets, external values | `#1d4ed8` | `#86a8f5` |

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

Derived from Okabe-Ito, darkened (light skin) or lightened (dark skin) until each clears 3:1 as a mark against `paper`, then tuned with `scripts/verify_palette.py` so every pair (and each against `accent`) stays apart under deuteranopia, protanopia and tritanopia. The orange/vermillion family is left out on purpose: that hue belongs to `accent`, which marks the focal series. Order matters; series take colors in this order. After changing any value here, run `verify_palette.py`.

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `series-1` | Blue | `#0b6fa4` | `#5fb3e6` |
| `series-2` | Bluish green | `#1f7f63` | `#4cc59f` |
| `series-3` | Reddish purple | `#a3507f` | `#dc8fbd` |
| `series-4` | Ochre | `#8c6d12` | `#e2c45e` |
| `series-5` | Indigo | `#35358d` | `#8b80e0` |
| `series-6` | Graphite (light) / taupe (dark) | `#5a6270` | `#8c8270` |

More than six categories is a design problem, not a palette problem: highlight one or two and grey the rest (`muted`), or split into small multiples.

### Ramps (sequential and diverging)

Comma-separated stops, low → high. Sequential ramps run from near-`paper` to strong, so low values recede in both skins. The diverging midpoint is the skin's neutral; use it only when the data has a true midpoint (zero change, a target, 50%).

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `seq` | Single-hue sequential (ColorBrewer Blues) | `#f2f7fb,#d6e6f3,#b3d1ea,#86b6dd,#5797cb,#2f78b5,#155a96,#0b3f6e` | `#1c2733,#1f3a55,#215276,#2a6a98,#3f86b8,#64a4d2,#93c3e6,#c9e1f4` |
| `seq-alt` | Perceptual multi-hue sequential (viridis) | `#fde725,#a0da39,#4ac16d,#1fa187,#277f8e,#365c8d,#46327e,#440154` | `#440154,#46327e,#365c8d,#277f8e,#1fa187,#4ac16d,#a0da39,#fde725` |
| `div` | Diverging, true midpoint only (RdBu) | `#b2182b,#d6604d,#f4a582,#fbe3d6,#f3f3f1,#d8e8f2,#92c5de,#4393c3,#2166ac` | `#e0656f,#c25a5a,#8f4a48,#4a3434,#2a2d33,#2f4256,#3f6f96,#6aa3d0,#9fcbee` |

`seq-alt` (viridis) runs light → dark on the light skin and dark → light on the dark skin, so "more" is always the stronger contrast against paper.

---

## Typography

| Role | Purpose | Light | Dark |
|---|---|---|---|
| `font-title` | Page H1 and annotation callouts (italic) | `'Newsreader', 'Iowan Old Style', Georgia, serif` | `'Newsreader', 'Iowan Old Style', Georgia, serif` |
| `font-sans` | Category labels, legend, series labels | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` | `'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif` |
| `font-mono` | Ticks, values, eyebrow, source line | `'IBM Plex Mono', ui-monospace, 'SF Mono', Menlo, monospace` | `'IBM Plex Mono', ui-monospace, 'SF Mono', Menlo, monospace` |

| Slot | Family | Size | Weight | Notes |
|---|---|---|---|---|
| Page title (H1) | `font-title` | clamp(1.5rem → 2.1rem) | 400 | The takeaway, never the topic |
| Dek (subtitle) | `font-sans` | 1rem | 400 | One sentence of context |
| Eyebrow | `font-mono` | 10px | 500, tracked 0.16em, uppercase | `<Chart type> · <period>` |
| Category / series label | `font-sans` | 12px | 600 | Direct labels in place of legends |
| Tick label | `font-mono` | 11px | 400 | `muted`, tabular figures |
| Value label | `font-mono` | 11px | 500 | Focal value in `accent` |
| Axis title | `font-mono` | 10px | 500, tracked 0.12em, uppercase | `soft` |
| Callout | `font-title` *italic* | 15px | 400 | Annotations only (rule 14) |
| Source line | `font-mono` | 10px | 400 | `soft`, bottom-left inside the SVG |

Numbers are always mono with tabular figures, so columns of values align. Names are always sans. The serif is reserved for the page title and editorial callouts.

### Font source

Font source: `web`

| Value | What ships | Network |
|---|---|---|
| `web` (default) | One Google Fonts `<link>` for Newsreader, Inter, IBM Plex Mono | One stylesheet request plus font files |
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
