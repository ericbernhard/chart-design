# Chart Selection Decision Tree

Use this file when picking a chart type, or when verifying that a proposed chart matches the data shape. The first section is the **canonical decision tree** (chart-type by variable structure). The second is the **Cleveland-Robbins-McGill perceptual hierarchy** — a filter that overrides chart-type defaults when comparison precision matters.

## Table of contents

1. The decision tree (variable type → chart)
2. The Cleveland-Robbins-McGill perceptual hierarchy
3. Reconciling the two: how to use them together
4. Edge cases and judgment calls

---

## 1. The decision tree

### NUMERIC

**One numeric variable**
- Histogram
- Density

**Two numeric variables — Not Ordered — Few points**
- Scatter plot
- Bubble plot
- Boxplot

**Two numeric variables — Not Ordered — Many points**
- 2D Density
- Hexbin
- Density

**Two numeric variables — Ordered**
- Connected Scatter
- Area plot
- Line plot

**Three numeric variables — Not Ordered**
- Boxplot
- Violin
- Bubble Plot
- 3d Scatter or Surface

**Three or more numeric variables — Ordered**
- Area
- Line plot
- Stacked area
- Stream graph

**More than three numeric variables — Not Ordered**
- Boxplot
- Ridge line
- Violin
- Correlogram
- Heatmap
- PCA
- Dendrogram

### CATEGORIC

**One categoric variable**
- Barplot
- Lollipop
- Circular barplot
- Treemap
- Pie chart

**Two categoric variables**
- Grouped barplot
- Stacked barplot
- Percent stacked barplot
- Heatmap

**Several categoric variables**
- Radar
- Parallel coordinates

### TIME SERIES

**One variable**
- Line chart
- Area chart
- Stream graph

**Several variables**
- Multi-line chart
- Stacked area chart
- Percent stacked area chart

### RELATIONAL

**Network**
- Network

**No value**
- Chord
- Arc diagram

**Value for nodes**
- Treemap
- Sunburst
- Dendrogram

**Value for edges**
- Sankey

### MAP

**Geographic representation**
- Bubble map
- Choropleth
- Connection map
- Hexbin map
- Cartogram

### CATEGORIC AND NUMERIC

**One numeric + one categoric**
- Boxplot
- Violin
- Barplot
- Lollipop

**Several numeric + categoric**
- Grouped barplot
- Stacked barplot
- Percent stacked barplot
- Heatmap

---

## 2. The Cleveland-Robbins-McGill perceptual hierarchy

Source: William S. Cleveland & Robert McGill, "Graphical Perception: Theory, Experimentation, and Application to the Development of Graphical Methods," *Journal of the American Statistical Association*, Vol. 79, No. 387, pp. 531–554 (Sep 1984). Refined empirically by Heer & Bostock, "Crowdsourcing Graphical Perception," *Proc. ACM CHI 2010*. Applied throughout Naomi Robbins, *Creating More Effective Graphs* (Wiley 2005).

Human accuracy at decoding values from visual encodings, from most accurate to least:

1. **Position along a common scale** (e.g., dots on the same axis) — most accurate
2. **Position on non-aligned scales** (e.g., dots in small multiples)
3. **Length** (e.g., bar height, with shared baseline)
4. **Angle / Slope** (e.g., pie wedges, line slopes)
5. **Area** (e.g., bubble size, treemap rectangles)
6. **Volume / Curvature** (e.g., 3D bars)
7. **Shading / Color saturation / Color hue** — least accurate

**Operational rule:** Use the highest-precision encoding available for the variable whose precise comparison matters most. If users need to know "is A bigger than B by exactly how much?" — use position or length. If users only need "A is in group X" — color hue is fine.

### Why this matters

- **Pie charts** rely on angle (rank 4). Bar charts use length on a common baseline (rank 3, near rank 1). This is why every analytical-rigor practitioner (Tufte, Cleveland, Robbins, Knaflic) prefers bars to pies.
- **Bubble charts** encode magnitude with area (rank 5). A bubble that's twice the value should be twice the area, not twice the diameter — and even then, viewers under-estimate the ratio. Use bubbles only when the third variable is a coarse magnitude signal, not a precise comparison.
- **Choropleth maps** use color saturation (rank 7). They are great for showing geographic *pattern* but bad for showing *precise rank* between regions. Pair with a dot plot or sorted bar chart when ranking matters.
- **Treemaps** use area (rank 5) and color (rank 7). They are good for showing hierarchy and approximate magnitude, but users will not accurately compare two non-adjacent rectangles.

---

## 3. Reconciling the two: how to use them together

The decision tree gives you a **set of candidate chart types** for a given data shape. The Cleveland hierarchy is a **filter** that picks among them — and sometimes overrides the tree entirely.

**Worked examples:**

**Example A — One categoric variable, ranking customers by revenue.**
- Decision tree: barplot, lollipop, circular barplot, treemap, pie chart.
- Cleveland filter: ranking → comparison matters → use length on a common baseline → **bar chart (sorted) or dot plot**. Treemap loses (area, rank 5). Pie loses (angle, rank 4). Circular bar loses (length but with non-aligned baselines — rank 2 instead of 3).
- **Choose:** sorted horizontal bar chart, or dot plot (Robbins-preferred) if categories are many or labels are long.

**Example B — One categoric variable, showing share of total budget.**
- Decision tree: barplot, lollipop, circular barplot, treemap, pie chart.
- Cleveland filter: the message is part-to-whole, not precise ranking. If there are ≤4 parts, a pie's coarseness is acceptable. If >4, a **stacked bar** (length on common baseline) or a **labeled bar chart with percentages** is more accurate.
- **Choose:** pie only if ≤4 categories AND part-to-whole is the literal message; otherwise stacked bar or labeled bar.

**Example C — Two numeric, ordered (time series), several variables.**
- Decision tree: multi-line, stacked area, percent stacked area.
- Cleveland filter: if users need to compare absolute values of individual series → **multi-line** (position on aligned scale). If they need the total → **stacked area** (length, but stacking distorts non-bottom series). If they need each series's share of total → **percent stacked area**.
- **Choose:** multi-line by default; stacked area only when the total trajectory is the message.

**Example D — Many regions, geographic.**
- Decision tree: choropleth, bubble map, hexbin map, cartogram.
- Cleveland filter: choropleth uses color saturation (rank 7). If precise inter-region comparison matters, the map is the *wrong primary chart* — supplement with a sorted dot plot or bar chart of the same data. Or use a **cartogram** to convert magnitude to position/area.
- **Choose:** choropleth as the spatial-pattern view + dot plot of top-N regions as the ranking view. Always normalize to rate (per capita / per area), never raw counts on regions of unequal size.

**Example E — Hierarchy with many leaves.**
- Decision tree: treemap, sunburst, dendrogram.
- Cleveland filter: treemap and sunburst both use area (rank 5). Good for spatial overview, bad for precise comparison.
- **Choose:** treemap for static print or stable hierarchies; sunburst for interactive drill-down; dendrogram when the tree structure (not the leaf values) is the message. Pair with a dot plot of top leaves for accurate ranking.

---

## 4. Edge cases and judgment calls

- **Bar vs dot plot.** Robbins prefers dot plots for many categories, long labels, or when the zero-baseline of bars is uninformative (e.g., heights of adult humans — nobody is 0 cm tall). Bars when zero is meaningful (e.g., counts, revenue, anything where "none of this thing" is a real possibility).

- **Stacked bar vs grouped bar vs small multiples.** Stacked when the *total* is the headline. Grouped when each sub-bar's comparison to its neighbor matters but groups are ≤3 sub-bars. **Small multiples (one panel per category)** when there are more than three sub-bars or when the comparison across categories matters more than within. Small multiples almost always win for 4+ sub-categories.

- **Pie chart.** Allowed if all three are true: (a) ≤4 categories, (b) part-to-whole is the literal message, (c) precise comparison between non-adjacent slices is not required. Otherwise: stacked bar or labeled bar chart.

- **3D charts.** Almost never. 3D bar charts and 3D pies distort all the encodings the chart is supposedly using (length, area, angle) by adding depth distortion. Exceptions: genuine 3D phenomena where the third axis is meaningful (terrain, molecular structure) and the viewer can rotate.

- **Dual-axis charts.** Knaflic's stated default is to avoid them. They invite the viewer to perceive correlations that exist only because the two axes were arbitrarily scaled. Use only when both series share a meaningful baseline (e.g., temperature in °C and °F) or when the audience is technically literate and the trade-off has been disclosed.

- **Bubble charts.** Encode third variable as bubble *area*, not diameter. Even so, viewers will under-estimate large bubbles relative to small ones. Pair with a label or use only when the third variable is a coarse signal (high/medium/low).

- **Word clouds.** Avoid. Length, area, and color all encoding the same thing (frequency) creates Cleveland-hierarchy collisions and viewers can't compare two non-adjacent words. A horizontal bar chart of the top-N terms beats it every time.

- **Radar / spider charts.** Tempting and almost always wrong. They use angle and area (ranks 4 and 5), the axes are arbitrarily ordered, and the polygon shape implies relationships between adjacent variables that don't exist. A small-multiple of bar charts (one per variable) is almost always clearer.

- **Heatmaps.** Color saturation (rank 7) for the value. Good for spotting clusters, bad for precise comparison. Pair with explicit numerical labels in cells when precise readings matter. Sort rows and columns by value or by clustering — never alphabetically unless the order itself is the message.

- **Sankey diagrams.** Good for flow and continuity through stages. Use only when the cumulative path of items through a process is the message. If the message is "where did most things end up," a stacked bar of final-stage destinations is clearer.

- **Sparklines.** Tufte's "datawords": word-sized line charts embedded in a sentence or table cell. Use in tables of KPIs, in news copy ("revenue rose ▁▂▃▅▇ last quarter"), and anywhere the trend matters but precise values do not.
