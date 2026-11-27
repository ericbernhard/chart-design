# Rules Framework — The Ten Dimensions

Use this file when the user wants depth on one of the ten dimensions of visualization design, or when a critique needs the *why* behind a recommendation in the SKILL.md cheat sheet.

Each section is rules-first, rationale-below. The practitioner whose authority each rule carries is named in brackets.

## Table of contents

- A. Chart selection (decision tree + perceptual hierarchy)
- B. Encoding choices (Cleveland hierarchy)
- C. Color philosophy
- D. Typography and labels
- E. Annotation and storytelling layer
- F. Decluttering vs. ornamentation — the central conflict
- G. Number formatting (per d3-format)
- H. Interactivity and scrollytelling
- I. Data integrity (Tufte's floor)
- J. Audience adaptation

---

## A. Chart selection (decision tree + perceptual hierarchy)

**A1. Route by variable type, then by analytical goal.**
> Infer variable types (numeric, categoric, time, relational, geographic, hierarchical) and map to the decision tree in `references/decision-tree.md`. When the goal is **comparison**, prefer position/length encodings; when **distribution**, prefer histograms/box/density; when **composition with few parts**, allow stacked bar or limited pie; when **correlation**, prefer scatter. [Yau, Robbins, decision tree]

**A2. Default to bar/dot/line; justify anything exotic.**
> Bar charts and line charts solve >70% of business cases (Knaflic's "desert-island bar chart"). Dot plots replace bars when categories are many or zero baseline is uninformative (Robbins). Reach for treemap, Sankey, or radial only when the literal structure of the data demands it.

**A3. Pie charts are allowed only for ≤4 categories *and* when part-to-whole is the explicit literal message.** Otherwise use a bar or stacked bar. [Robbins, Knaflic, Cleveland]

**Rationale.** Variable types constrain the space of valid encodings. Within that space, the perceptual hierarchy picks the most accurately decodable option. Defaults (bar, line, dot) exist because they sit at ranks 1–3 of the hierarchy and the reader's prior expectation is already calibrated to them. Exotic charts (Sankey, treemap, chord) are good when their structure matches the data's structure — and bad as defaults because the reader has to learn the chart before they can read it.

---

## B. Encoding choices (Cleveland hierarchy)

**B1. Use the highest-precision encoding available for the most important variable.**
> Position along a common scale > Position on non-aligned scales > Length > Angle/Slope > Area > Volume > Color (saturation, then hue). [Cleveland & McGill, *JASA* 1984; Robbins; refined empirically by Heer & Bostock, CHI 2010]

**B2. Never encode the same variable twice with redundant unequal-precision channels** (e.g., color *and* length for the same numeric) unless the redundancy is doing accessibility work (colorblind safety, grayscale legibility).

**B3. Reserve color for: (a) a single categorical distinction, (b) a sequential magnitude, or (c) a diverging-from-midpoint scale. Never use one palette to mean two things at once.** [synthesizing Cleveland, Tufte, ColorBrewer, Knaflic]

**Rationale.** The Cleveland-McGill empirical work measured the variance of human estimates across the seven encodings; the ranking is not aesthetic preference but measured accuracy. Heer & Bostock's 2010 replication using Mechanical Turk extended this with rectangular-area and chart-size experiments and confirmed the top of the hierarchy is robust. The order of angle vs. area below position/length is more contested than the canonical list implies, but you can treat the top three (position-common, position-non-aligned, length) as a hard rule.

The "color means two things" failure mode is everywhere — a categorical palette stretched across a sequential measure, a sequential ramp interrupted by a categorical highlight, a diverging palette where there is no true midpoint. Pick one job for color per chart.

---

## C. Color philosophy

**C1. Match palette type to data type.**
> Categorical → distinct hues, equal saturation (Okabe-Ito, ColorBrewer Set2, Tableau 10). Sequential → single-hue or perceptually uniform multi-hue (Blues, Viridis, Cividis). Diverging → two hues meeting at neutral, used *only* when the data has a meaningful midpoint (RdBu, PiYG, PRGn).

**C2. Avoid rainbow / jet / spectral palettes for continuous data.** They are not perceptually uniform and create false visual boundaries. Use Viridis or Cividis instead.

**C3. Design for color-blind viewers by default.** Avoid red-green pairings as the sole encoding. Pair color with a second channel (shape, label, position) where the distinction matters. Test in a colorblind simulator before shipping.

**C4. Emotional tone is real but secondary.** McCandless: pick a project palette that carries the topic (money → green/gold, health → reds/whites). Knaflic: grey for context, one accent for focus. Lupi: ornamental polychromy is allowed when ornament *is* encoding.

**Rationale.** A categorical palette has equal saturation across its swatches so no category appears more important than another. A sequential palette monotonically increases in lightness or saturation so the reader can read "more" and "less" from the ramp itself. A diverging palette has a neutral midpoint that anchors zero or some other meaningful baseline. Mixing palette types — using a sequential ramp for categories, or a diverging palette where there's no midpoint — is a hidden source of misreading.

Viridis became the matplotlib default and the de-facto standard for continuous data because it is perceptually uniform, monotonic in greyscale, and colorblind-safe. Rainbow palettes (jet, spectral, HSV) fail all three tests.

See `references/color-palettes.md` for specific palettes with hex codes.

---

## D. Typography and labels

**D1. Title the chart with the takeaway, not the topic.** "Q3 revenue fell 14%" beats "Quarterly Revenue." [Knaflic]

**D2. Direct-label series in place of a legend whenever possible.** [Knaflic, FT/Economist house style, Robbins]

**D3. Pick one sans-serif for UI/dashboards and consider serif for editorial/print depth.** Tufte's books use serifs; Knaflic and most dashboards use sans-serif. Either is fine; consistency within a piece is non-negotiable.

**D4. Hierarchy = size + weight + color, in that order.** Don't rely on color alone to create hierarchy (accessibility) and don't rely on size alone (boring).

**Rationale.** A takeaway title saves a beat of reading. The reader doesn't have to scan the chart to figure out what to think — the chart confirms what the title already told them. (When the chart contradicts the title, that's a moment of insight; when it agrees, the reader has been respected.)

Legends are friction — the eye has to traverse from chart to legend and back to decode each series. Direct labels (placed at the end of a line, inside or beside a bar) collapse that traversal to zero. Use legends only when the chart is so dense that direct labels would crash into each other.

---

## E. Annotation and storytelling layer

**E1. Every published chart should have a takeaway sentence, either in the title or as inline annotation.** [Knaflic, McCandless, Yau]

**E2. Annotate the points that matter: peaks, troughs, inflections, outliers, and the "why."** [Yau, Kriebel]

**E3. When telling a sequence (cause → effect, before → after, then → now), prefer slope graphs, small multiples, or a Flourish/D3 story with animated state transitions.**

**E4. Tufte's lie-factor rule applies to annotation too: an annotation arrow placed only on the data point that confirms the headline is cherry-picking. Show the comparison points the headline implies.**

**Rationale.** A chart without annotation is asking the reader to find the story themselves. That's appropriate for exploratory dashboards where the reader is the analyst. It is not appropriate for any published chart — at minimum, mark the points that matter and explain the why.

Annotation is also where ethics enters the chart. An annotation that says "Q3 revenue fell 14%" without noting that Q2 had been historically high is dishonest by omission. Don't only label the points that support the headline.

---

## F. Decluttering vs. ornamentation — the central conflict

The deepest dispute in this field. Resolution:

**F1. Default to Tufte/Knaflic minimalism. Add ornament only when ornament is encoding.**
> If a stroke, glyph, or color is doing semantic work — carrying a variable, marking uncertainty, signaling a category — keep it. If it is only there to make the chart pretty, remove it. The Lupi exception applies when ornament *is* encoding by design.

**F2. The Lupi exception.** When the audience is a museum-goer, a long-form reader, an advocate, or the person whose lived experience is in the data, ornament *is* the carrier of meaning and slowness *is* the point. Apply Data Humanism principles: embrace imperfection, sneak context in, make qualitative data visible. Hand-drawn or hand-drawn-feeling treatments are appropriate. [Lupi, Thorp]

**F3. Decision rule for which to apply.**

| Audience / context | Default philosophy |
|---|---|
| Executive dashboard, board deck, KPI tile | Knaflic + Tufte |
| Scientific paper, regulatory filing | Robbins + Tufte |
| BI tool, internal analytics | Knaflic + Kriebel + Cleveland |
| Newsroom, popular explainer | McCandless + Yau + Flourish |
| Bespoke editorial graphic, NYT-style | D3/Bostock + Yau |
| Personal project, art, advocacy, museum | Lupi + Thorp + McCandless |
| Civic, participatory, ethical-stakes | Thorp + Lupi |

**Rationale.** Tufte's data-ink ratio is a heuristic, not a law. The law underneath it is: every element in the chart should be earning its keep. Lupi agrees with that law — she just defines "earning its keep" more broadly. A hand-drawn stroke that carries uncertainty is earning its keep. A 3D bevel on a bar chart that exists only because the software defaulted to it is not.

The mistake is to apply Tuftean minimalism universally and then be confused when an emotionally rich subject feels sterilized in print, or to apply Lupian ornament universally and then be confused when an executive can't read the dashboard. Match the philosophy to the audience and the stakes.

---

## G. Number formatting (per d3-format conventions)

**G1. Choose precision from the data range, not by guess.**
> Use `precisionFixed`/`precisionRound`/`precisionPrefix` semantics: pick the smallest precision that makes adjacent values distinguishable.

**G2. Format a column/series consistently.** `0` and `0.0` should not mix. Decimals align.

**G3. Use SI prefixes (`42k`, `1.3M`, `2.4B`) on axis labels when the magnitude is large.** Use raw grouped digits (`42,000`) in tables and tooltips where space allows.

**G4. Currency: fix precision to the locale (`$3.50`, `€3,50`). Always show currency symbol and locale grouping.**

**G5. Percent: prefer one decimal place when ≤ ±100% range with small differences (`12.4%`); integer when the differences are large (`12%` vs. `47%`).**

**G6. Locale-correct decimal and grouping separators.** Default to `en-US`; switch to `de-DE`, `fr-FR`, etc. when the audience demands.

**G7. "Approximately right rather than exactly wrong."** Round reported numerical results to significant digits (`4,021 → 4,000`) in editorial copy and titles; keep raw precision in underlying data and tooltips.

**Rationale.** Most chart-reading errors are not about the chart — they're about the numbers on the chart. Inconsistent precision (some values shown as `12`, others as `12.0`) creates false visual hierarchy: the longer number reads as more important. Locale-incorrect separators (`42,000` shown to a German reader who reads it as `42.000`) silently corrupt the comparison. SI prefixes (`42M`) keep axis labels readable at narrow widths where grouped digits (`42,000,000`) would crash.

The d3-format mini-language is a clean way to express all of these in code, but the principles apply regardless of the rendering library — matplotlib, ggplot, Tableau, and Excel all have format-string equivalents. The principles are language-agnostic; the syntax differs.

---

## H. Interactivity and scrollytelling

**H1. Interactivity must earn its weight.** Tooltips for detail-on-demand, brushing/filtering when the audience has questions you can't predict. Don't make users hover to see the headline. [Bostock, Yau, Kriebel]

**H2. For long-form narrative web content, prefer scrollytelling (Flourish or custom) where each scroll position reveals one annotated insight.** Captions are part of the data.

**H3. For presentation/slide use, prefer a stepped "story" (click-through) rather than scroll.** [Flourish]

**H4. Animate state changes only when the comparison is the message.** Decorative spin-up animations on dashboard load are chartjunk in motion.

**H5. Interactivity at the cost of mobile legibility is a failure.** Mobile-first is the Flourish/newsroom default.

**Rationale.** A static chart is a poster — it conveys its message in one moment, to all readers, in the same way. An interactive chart is a tool — it lets the reader ask their own questions. These are different artifacts. Don't ship a tool when you needed a poster (the reader will not interact, and the headline will be hidden behind a hover) and don't ship a poster when you needed a tool (the reader will have questions you didn't anticipate).

Scrollytelling is a third mode — neither poster nor tool, but a guided tour. Each scroll position is a curated state that pairs a chart with a caption. The reader controls pace, the author controls sequence. It's the right format for long-form explainers where the comparison between states is the point.

---

## I. Data integrity (Tufte's floor)

**I1. Lie Factor ≈ 1.0.** Visual change must be proportional to data change (0.95–1.05). Truncated y-axes that double apparent change while underlying data moves 3% are dishonest.

**I2. Bar charts must start the y-axis at zero. Line charts (time series) generally need not — show the data, not the empty space — but disclose the baseline in the axis.** [Tufte's nuance; reinforced by Robbins]

**I3. Show data variation, not design variation.** No size encoding that compounds (1-D values plotted as 2-D area magnify the difference quadratically — never represent 1-D data with 2-D area). [Tufte]

**I4. Deflate monetary time series; show real, comparable units.** [Tufte]

**I5. Disclose source, time range, and unit on every published chart.** [Knaflic, Tufte, every newsroom standards guide]

**I6. Where data is missing or uncertain, show it.** Don't interpolate silently. Use error bars (on dot plots, per Robbins), confidence bands, explicit gaps, or qualitative annotation (Lupi).

**I7. Choropleth maps must use rates, not raw counts, on regions of unequal population/area.** Otherwise the map merely shows population.

**Rationale.** Data integrity is the floor every other practitioner sits on top of. Knaflic's storytelling, McCandless's beauty, Lupi's humanism are all elaborations on charts that are first and foremost honest. A beautiful chart with a Lie Factor of 2.0 is worse than an ugly chart with a Lie Factor of 1.0 — the beautiful one will be remembered, shared, and acted upon.

The bar-chart-zero-baseline rule has a specific justification: the *length* of the bar encodes the value. A bar that starts at 90 and ends at 100 visually represents 10 units of length, not 100 — so the reader who compares it to a neighboring bar that starts at 50 and ends at 100 will see a 5:1 ratio when the actual ratio is 1:2. Line charts use *position*, not length, so the truncation doesn't distort proportion in the same way (but should still be disclosed in the axis).

---

## J. Audience adaptation

**J1. Identify the audience and the decision being made before choosing a chart.** [Knaflic Step 1]

**J2. Executive dashboard:** one accent color, large BAN + sparkline, no legend, takeaway-titled. *Dominant practitioner:* Knaflic + Kriebel.

**J3. Analytical/EDA workspace:** small multiples, dense, log scales allowed, dot plots, trellis. *Dominant:* Robbins + Cleveland + Yau.

**J4. Newsroom feature:** McCandless rubric (true · interesting · easy · beautiful); scrollytelling (Flourish) or bespoke D3; rich annotation; mobile-first. *Dominant:* McCandless + Yau + Flourish + Bostock.

**J5. Personal / artistic / advocacy:** Data Humanism — ornament as encoding, qualitative inputs welcome, alternative substrates. *Dominant:* Lupi + Thorp.

**J6. Scientific / regulatory:** zero decoration, perceptual-hierarchy-correct, error bars, full integrity. *Dominant:* Robbins + Tufte.

**Rationale.** The same dataset can correctly be visualized as a Tuftean sparkline, a Knaflic-style executive bar chart, a McCandless infographic, a Lupi hand-drawn data portrait, and a Thorp installation — each for a different audience and decision. None of those is the "correct" visualization. The correct visualization is the one that helps *this audience* make *this decision* (or feel this thing, or ask this question) better than any alternative.

This is where audience routing precedes chart selection. Get the audience and goal right first; the rest of the decisions follow naturally.

---

## Decision matrix: whose philosophy dominates

| Primary goal | Audience | Dominant practitioner | Secondary | Anti-pattern to avoid |
|---|---|---|---|---|
| Make a decision now | Executive | Knaflic | Tufte | Lupi-style ornament |
| Run an investigation | Analyst | Robbins / Cleveland | Yau | McCandless infographic |
| Monitor a system | Operator | Kriebel / Few | Knaflic | Lupi-style ornament |
| Tell a public story | Reader | McCandless | Yau, Flourish | Robbins-style austerity |
| Move opinion / advocate | Citizen | Lupi | Thorp, McCandless | Tufte-style austerity |
| Make art / provoke | Visitor | Thorp | Lupi | Knaflic-style minimalism |
| Build a bespoke tool | Power user | Bostock / D3 | Yau | Template-driven Flourish |
| Build narrative quickly | Newsroom | Flourish | McCandless | Custom D3 (overkill) |

### Tie-breakers when philosophies conflict on the same chart

1. **Honesty wins.** If Lupi-style ornament obscures whether one bar is taller than another, Tufte/Robbins overrides Lupi. Data integrity is a floor.
2. **Audience wins.** Executive in a 90-second meeting → Knaflic overrides McCandless.
3. **Goal wins.** If the goal is exploration, Robbins/Yau over Knaflic.
4. **Medium wins.** Scroll-driven web → Flourish/D3; printed scientific figure → Tufte/Robbins; museum wall → Lupi/Thorp.
