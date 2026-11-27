# Color Palettes — Actionable Reference

Load this file when picking or critiquing colors specifically. Includes named palettes with hex codes, when to use each type, and accessibility guidance.

The one-line summary from SKILL.md: **categorical → Okabe-Ito / ColorBrewer Set2; sequential → Viridis / single-hue ColorBrewer; diverging → RdBu / PiYG; never rainbow.**

## Table of contents

1. The three palette types
2. Recommended categorical palettes
3. Recommended sequential palettes
4. Recommended diverging palettes
5. Anti-palettes — what to avoid
6. Accessibility — colorblind safety, contrast, dark mode
7. Practitioner-specific palette guidance

---

## 1. The three palette types

Match palette type to data type. This is the single most common color mistake — using the wrong type creates implicit visual ordering or false midpoints.

**Categorical** — for unordered groups (regions, products, customer segments). All swatches should be visually equal in saliency. No swatch should appear "more" than another.

**Sequential** — for ordered magnitudes (counts, percentages, intensity). The palette should be monotonic — moving from low to high in lightness, saturation, or both. The reader should be able to read "more" from the color alone.

**Diverging** — for ordered magnitudes with a meaningful midpoint (gain vs. loss, hot vs. cold, above vs. below average). Two hues meet at a neutral value. Use _only_ when the midpoint is real.

---

## 2. Recommended categorical palettes

### Okabe-Ito (8 colors, colorblind-safe)

Designed by Masataka Okabe and Kei Ito specifically for colorblind accessibility. The de-facto standard for scientific publication.

| Name           | Hex       |
| -------------- | --------- |
| Black          | `#000000` |
| Orange         | `#E69F00` |
| Sky blue       | `#56B4E9` |
| Bluish green   | `#009E73` |
| Yellow         | `#F0E442` |
| Blue           | `#0072B2` |
| Vermillion     | `#D55E00` |
| Reddish purple | `#CC79A7` |

When to use: anything published, anything analytical, anything where colorblind users may read it (always).

### ColorBrewer Set2 (8 colors, soft pastel)

| Name     | Hex       |
| -------- | --------- |
| Teal     | `#66C2A5` |
| Coral    | `#FC8D62` |
| Lavender | `#8DA0CB` |
| Pink     | `#E78AC3` |
| Lime     | `#A6D854` |
| Mustard  | `#FFD92F` |
| Tan      | `#E5C494` |
| Grey     | `#B3B3B3` |

When to use: softer editorial work where saturation would feel aggressive. Less colorblind-safe than Okabe-Ito but more print-friendly.

### When more than ~8 categories

Don't. If you have 12+ categories, your chart is showing too much. Group the long tail into "other," show the top-N explicitly, or use small multiples instead of color.

---

## 3. Recommended sequential palettes

### Viridis (perceptually uniform, colorblind-safe, prints in greyscale)

Default sequential palette in matplotlib since 2017. Goes from dark purple (`#440154`) through teal (`#21918C`) to bright yellow (`#FDE725`). Perceptually uniform — equal data steps look like equal color steps.

Use for: heatmaps, choropleths, continuous color encoding. Almost always the right answer for sequential continuous data.

### Cividis (Viridis for severe colorblindness)

A 2018 variant designed for monochromatic colorblindness as well as regular trichromatic vision. Dark blue (`#00224E`) through grey to yellow (`#FEE838`).

Use for: anything Viridis would be used for, when extra colorblind-safety is needed.

### ColorBrewer multi-hue (YlOrRd, YlGnBu, BuPu, etc.)

Yellow-Orange-Red, Yellow-Green-Blue, Blue-Purple, and similar gradients that traverse two or three hues while still monotonically increasing in lightness/saturation. More expressive than single-hue, still perceptually monotonic.

Use for: choropleths and heatmaps where Viridis's specific colors don't suit the context.

---

## 4. Recommended diverging palettes

### RdBu (red-blue, classic political/financial divergence)

Strong red (`#67001F`) through white (`#F7F7F7`) to strong blue (`#053061`). The reference diverging palette.

Use for: gain/loss, above/below average, hot/cold, agree/disagree. Note: red carries strong "bad/danger" connotation in most cultures; if positive variance should not feel negative, prefer PuOr or PRGn.

### PuOr (purple-orange)

Purple (`#2D004B`) through white to orange (`#7F3B08`). Less emotionally loaded than RdBu.

Use for: divergence where the two sides should not feel "good" and "bad."

### PRGn (purple-green)

Purple to white to green. Often used for political maps where red/blue is already loaded with party color.

### PiYG (pink-yellow-green)

Pink through pale yellow to green. Higher saturation, more editorial feel.

### Note: do not use RdBu or any diverging palette when there is no meaningful midpoint.

If the data is "small to large" with no zero or no average crossing, use a sequential palette, not diverging.

---

## 5. Anti-palettes — what to avoid

### Rainbow / Jet / Spectral for continuous data

Rainbow palettes (matplotlib's `jet`, MATLAB's old default, HSV) are _not_ perceptually uniform. They create false visual boundaries (the yellow band is much brighter than the surrounding green and red, so reader perceives a discontinuity that isn't in the data). They also fail in greyscale and for several types of colorblindness.

Replace with Viridis, Cividis, or any perceptually uniform alternative.

### Red-green as the only encoding

Red-green colorblindness affects roughly 8% of men of European descent. A chart whose only encoding of "good vs. bad" is red vs. green is unreadable to that group. Pair red-green with shape (▲/▼), label (+/−), or position.

### Saturated everything

A chart where every series is at full saturation creates competition for attention — nothing emphasizes anything. Reserve full saturation for the _one_ series the reader should focus on; mute the others to grey or low-saturation versions of their hue.

### "Brand palettes" with no functional structure

Brand guidelines often specify a palette without distinguishing categorical/sequential/diverging use. Adapt: use the brand's categorical colors for categorical data, but build a brand-compatible sequential ramp (light tint to dark shade of the brand primary) for sequential data. Don't force the brand palette where it doesn't fit.

---

## 6. Accessibility — colorblind safety, contrast, dark mode

### Colorblind safety

Aim for palettes that survive simulation through deuteranopia (most common), protanopia, and tritanopia. Okabe-Ito and Viridis/Cividis are designed for this. ColorBrewer marks colorblind-safe palettes explicitly.

Tools: Coblis (online), Sim Daltonism (Mac), Colorblindly (Chrome extension), or matplotlib's `colormaps` documentation which shows colorblind simulations.

### Contrast

Text on charts must meet WCAG AA contrast minimum (4.5:1 for normal text, 3:1 for large text). This is usually fine for axis labels on white backgrounds; check it explicitly for labels overlaid on colored bars or shaded backgrounds.

### Dark mode

A chart designed for white background does not automatically work on dark background. Sequential palettes that go light-to-dark on white must go dark-to-light on dark. Categorical palettes generally survive but may need saturation adjustments. Test both modes if the chart will be embedded somewhere both exist.

---

## 7. Practitioner-specific palette guidance

**Tufte.** Muted, monochromatic-leaning. One accent for emphasis, everything else in grey. The accent is often a strong red or a steel blue.

**Knaflic.** Same as Tufte for executive work — grey context, one accent color (often blue) for focus, all other series faded to light grey. Her published examples lean on `#1F77B4`-style blues for focus and `#BFBFBF`-style greys for context.

**McCandless.** Saturated, branded-per-project. Each book or piece has its own palette that carries the topic (money projects use green/gold; health projects use reds/whites). Inside a single piece, the palette is consistent and highly recognizable. Color is a meaning-bearing channel here, not background.

**Lupi.** Polychromatic, often hand-mixed, with palettes drawn from the subject (a project about long Covid uses palettes drawn from medical chart colors; a project about a season uses palettes drawn from seasonal pigments). Saturation varies inside a single piece because saturation itself can encode a variable.

**Robbins / Cleveland.** Mostly black-and-grey with shape and position carrying the work. When color is used, two-tone (one categorical highlight, one background grey) or a single sequential ramp.

**Yau.** Editorial palettes — muted, slightly warm, sometimes a single accent. His blog default leans on warm greys and a periwinkle blue.

**Flourish / newsroom.** House style usually inherited from the publication (FT uses pink and red on cream; NYT uses muted four-color editorial; Economist uses red-on-cream and blue-on-cream). Inside Flourish, defaults are Tableau-10-adjacent.

**ColorBrewer.** Not a practitioner but a reference. Cynthia Brewer's research at Penn State produced the canonical sequential, diverging, and qualitative palettes for cartography. The `colorbrewer2.org` interactive tool is the right place to pick a choropleth palette.

---

## Code-side reference (d3 / matplotlib / R)

### D3

```javascript
// Categorical
const color = d3.scaleOrdinal(d3.schemeTableau10);
// or: d3.schemeCategory10, d3.schemeSet2, d3.schemeDark2

// Sequential continuous
const color = d3.scaleSequential(d3.interpolateViridis).domain([0, 100]);
// or: interpolateBlues, interpolateYlOrRd, interpolateCividis

// Diverging continuous
const color = d3.scaleDiverging(d3.interpolateRdBu).domain([-10, 0, 10]);
// or: interpolatePuOr, interpolatePRGn, interpolatePiYG
```

### Python (matplotlib)

```python
import matplotlib.pyplot as plt
# Categorical
cmap = plt.cm.tab10  # or tab20, Set2, Dark2
# Sequential
cmap = plt.cm.viridis  # or cividis, Blues, YlOrRd
# Diverging
cmap = plt.cm.RdBu_r  # _r reverses; or PuOr, PRGn, PiYG
```

### R (ggplot2)

```r
# Categorical
scale_color_brewer(palette = "Set2")
scale_color_okabeito()  # via ggokabeito package
# Sequential
scale_fill_viridis_c()
scale_fill_distiller(palette = "Blues")
# Diverging
scale_fill_distiller(palette = "RdBu")
```

For the d3 case, the full list of palettes is at `d3-scale-chromatic` — `https://d3js.org/d3-scale-chromatic`.
