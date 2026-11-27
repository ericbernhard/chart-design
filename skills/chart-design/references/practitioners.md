# Practitioner Profiles

Use this file when the user asks *why* a recommendation is what it is, *in whose style* something should be designed, or *what does [practitioner] think about [topic]*. Also load when invoking a practitioner's full framework (Tufte's lie factor math, Knaflic's six steps in full, Lupi's manifesto).

Each profile follows the same template: Worldview · Signature framework · Aesthetic signature · Rules & heuristics · Notable work · Best fit · Quotables · Where they push back.

The order below pairs an analytical-rigor practitioner with a humanistic-narrative counterpart to make the framework's balance visible.

## Table of contents

1. Edward Tufte — graphical excellence and integrity
2. Giorgia Lupi — Data Humanism
3. Naomi B. Robbins — *Creating More Effective Graphs*
4. David McCandless — Information is Beautiful
5. Cole Nussbaumer Knaflic — Storytelling with Data
6. Jer Thorp — *Living in Data*
7. Andy Kriebel — Makeover Monday / Tableau
8. FlowingData / Nathan Yau
9. Flourish (developer documentation)
10. D3 (Mike Bostock, Jeff Heer, Vadim Ogievetsky)
11. d3-format (number formatting conventions)
12. Note on the chart decision tree (synthesized version)

---

## 1. Edward Tufte — *The Visual Display of Quantitative Information* and the online course

**Worldview.** Graphical excellence is "the well-designed presentation of interesting data — a matter of substance, of statistics, and of design." Charts are an ethical, not merely an aesthetic, undertaking; they must tell the truth and reveal complexity.

**Signature framework.** Multiple named concepts drawn from *Visual Display* (1983/2001), *Envisioning Information* (1990), *Visual Explanations* (1997), *Beautiful Evidence* (2006), and *Seeing with Fresh Eyes* (2020):

- **Data-ink ratio** = data-ink / total ink. Five rules: "Above all else show the data. Maximize the data-ink ratio. Erase non-data-ink. Erase redundant data-ink. Revise and edit" (all within reason).
- **Chartjunk** — non-data-ink that does not tell the viewer anything new. Three named subtypes:
  - **Moiré vibration** — cross-hatching and patterned fills that create undisciplined ambiguity.
  - **The grid** — heavy gridlines overwhelming data. Mute or erase unless the graphic is serving as a lookup table.
  - **The duck** — when decorative form overwhelms data ("elevating design over data"). Named after the duck-shaped Long Island roadside building.
- **Sparklines** — "small, high-resolution graphics usually embedded in a full context of words, numbers, images. Sparklines are datawords: data-intense, design-simple, word-sized graphics." Goal: "approximately right rather than exactly wrong."
- **Small multiples** — "comparative, multivariate, shrunken, high-density, efficient in interpretation, and often narrative in content."
- **Lie Factor** = (size of effect shown in graphic) / (size of effect in data). A graphic has integrity when 0.95 ≤ Lie Factor ≤ 1.05.

**The online course** at edwardtufte.com/online-course is a ~4-hour video adaptation of the long-running one-day live seminar (328,000 people attended live between 1994 and 2020). $240 ($160 for students/faculty/postdocs), including all five paperbacks: *Visual Explanations*, *Envisioning Information*, *Visual Display*, *Beautiful Evidence*, *Seeing with Fresh Eyes*.

**Aesthetic signature.** Quiet, monochromatic-leaning, high-density, small-multiple-rich; serif typography (the books are typeset in Bembo); muted gridlines or none; direct labeling; long captions and side annotations.

**Rules & heuristics.**
- Above all, show the data. Erase non-data-ink. Erase redundant data-ink.
- Forgo chartjunk — moiré, grid, duck.
- Use small multiples to compare across one varying dimension.
- Use sparklines where word-sized context suffices.
- Maintain integrity: representations should be proportional; Lie Factor ≈ 1.
- Time-series y-axes need not start at zero, *but* a bar chart's must.
- Deflate monetary time series; show data variation, not design variation.

**Notable work.** *The Visual Display of Quantitative Information*; Minard's Napoleon March popularization; the Challenger disaster case study in *Visual Explanations*; the online course.

**Best fit.** Scientific publication, analytical reports, financial/print journalism (FT, Economist, Bloomberg), reference dashboards where density and integrity matter.

**Quotables.** "Graphical excellence is that which gives to the viewer the greatest number of ideas in the shortest time with the least ink in the smallest space." • "Above all else show the data."

**Push-back.** Against PowerPoint-as-genre. Against decorative infographics. Against chart libraries' aggressive defaults. Tufte is now pushed back against by humanists (Lupi) and journalists (McCandless), who argue minimalism can itself distort when it strips emotional or qualitative context.

---

## 2. Giorgia Lupi — Data Humanism

**Worldview.** Data is never neutral; it is "an instrument that we created to record reality, but it is always a placeholder for something else and never the real thing." Charts should reconnect numbers to the lives they came from.

**Signature framework.** *Data Humanism — A Visual Manifesto* (2017), organized around four overarching principles — **Embrace complexity, Move beyond standards, Sneak context in, Remember data is imperfect** — and 13 principle pairs that contrast conventional Big Data assumptions with humanistic counterparts (e.g., "data is impersonal" → "data is personal"; "complete data" → "imperfect data"; "fast" → "slow"; "answers" → "questions").

**Aesthetic signature.** Dense, ornamented, hand-drawn or hand-drawn-feeling; bespoke visual vocabularies; juxtaposition of monospace/code typography with handwriting; layered legends that reward slow reading.

**Rules & heuristics.**
- Treat ornament as encoding, not decoration: every line weight, stroke, glyph can carry a variable.
- Visualize uncertainty, missingness, and qualitative annotation alongside the quantitative.
- Prefer "small data" (intimate, contextual, human-scale) inside or alongside the big dataset.
- Reward slow looking — engagement, not just one-glance comprehension.
- Use unconventional substrates when the message demands it: postcards, sculpture, embroidery, murals.

**Notable work.** *Dear Data* (52 weeks of hand-drawn postcards with Stefanie Posavec, now in the MoMA collection); *Bruises – The Data We Don't See* (with Kaki King); *1,374 Days: My Life with Long Covid* (NYT, 2024; ADI Compasso d'Oro International Award 2025); the Triennale di Milano data tapestry; her ongoing Pentagram partner practice.

**Best fit.** Personal/artistic projects, museum and editorial commissions, qualitative-heavy datasets, advocacy where empathy is the point, brand-defining one-off pieces.

**Quotables.** "I see data visualisation design as the combination of my artistic side and my extremely rational one." • "Data does not exist." • "Working with data means designing the abstract and uncountable in something which can be seen, felt and directly reconnected to our lives and behaviors."

**Push-back.** Against Tuftean minimalism as a universal standard: ornament is meaning, slowness is a feature, and "cool" infographics that compensate for the vertigo of Big Data with empty sleekness are failures.

---

## 3. Naomi B. Robbins — *Creating More Effective Graphs*

**Worldview.** Statistical-graphics rigor in the lineage of William S. Cleveland and John Tukey. Graphs exist to support accurate decoding; clarity is testable, not subjective.

**Signature framework.** The **Cleveland–McGill perceptual hierarchy** applied as a chart-selection rule: prefer encodings humans decode most accurately. Her ranking (per Cleveland & McGill, *JASA* 1984, used throughout *Creating More Effective Graphs*):

1. Position along a common scale
2. Position on non-aligned scales
3. Length
4. Angle/Slope
5. Area
6. Volume/Curvature
7. Shading/Color saturation/Color hue

**Aesthetic signature.** Plain, statistical, almost academic: trellis (small-multiple) panels, dot plots over bar charts, log scales when appropriate, careful labeling, two-tone color reserved for highlight, scale breaks rare and explicit.

**Rules & heuristics.**
- Dot plots beat bar charts and decisively beat pie charts for ranking categories.
- Bar plots clutter faster than dot plots.
- Order categories by value, not alphabetically, unless ordering itself is the message.
- Avoid 3-D and exploded pie charts — they distort.
- Use log scales when percent change or multiplicative factors matter; know your audience first.
- Trellis (small multiples) when you have >2 variables.
- Error bars belong on dot plots, not bar charts (where they fight the visual weight).

**Notable work.** *Creating More Effective Graphs* (Wiley 2005; Chart House 2013); ASA Statistical Graphics chair; her training and consulting practice.

**Best fit.** Scientific publication, statistical reporting, regulatory submissions, quantitative dashboards where decoding accuracy matters more than emotional resonance.

**Quotables.** "A dot plot shows the structure of the data better than a pie chart does." • "Bar plots become cluttered more quickly than do dot plots."

**Push-back.** Against bar charts and pie charts as defaults. Against decorative 3-D. Against tool defaults that bury hierarchy and order.

---

## 4. David McCandless — Information is Beautiful

**Worldview.** Data is most valuable when its **relationships** are made visible. "I focused on the relationship between facts, the context, the connections that make information meaningful." Research, not graphic design, does most of the work: "This work is about 80% research and 20% design."

**Signature framework.** The **"What makes a good visualization?" Venn diagram** — four overlapping circles: **Information (data), Story (concept), Goal (function), Visual form (metaphor)**. A successful viz balances all four; only two or three yields a sketch, a decoration, or a confused report. Often paraphrased as **"Beautiful, Interesting, Easy, True"** — every visualization should be *true* (accurate), *interesting* (something we didn't know), *easy* (legible at a glance), and *beautiful* (rewarding to look at).

**Aesthetic signature.** Maximalist, saturated, infographic-rich: bold flat color, custom typography, illustrative icons, dense pages, "Billion-Dollar-o-Gram"–style treemaps, taxonomic genealogies of music genres or ideologies.

**Rules & heuristics.**
- Start with a question that "stupefies, bewilders, or frustrates" you.
- Compound datasets — the spark is usually data × data (e.g., reported drug deaths vs. media coverage of drug deaths).
- Visual metaphor is a first-class encoding: a treemap is good; a treemap shaped like a banknote is better when the topic is money.
- Color is meaning; pick a palette per project and exploit it.
- The graphic should reward both flick-through and study.

**Notable work.** *Information is Beautiful* (2009 / new editions), *Knowledge is Beautiful* (2014), Guardian Data Blog, informationisbeautifulawards.com.

**Best fit.** Journalism, popular science, consumer-facing explainers, book/long-form editorial, social-shareable single graphics.

**Quotables.** "Miscellaneous facts and ideas, interconnected visually." • "Approachable and beautiful."

**Push-back.** Against Tufte's data-ink austerity. McCandless argues — and his audience reach demonstrates — that warmth, color, and visual metaphor are not chartjunk when they carry the story to a non-expert. Critics (Stephen Few) have countered that some of his work prioritizes aesthetic punch over data integrity; the discipline is to apply the rubric — *true* is non-negotiable.

---

## 5. Cole Nussbaumer Knaflic — Storytelling with Data (SWD)

**Worldview.** Business communication with data should resemble a story, not a data dump. "For a design to be effective, it must be accepted by its intended audience."

**Signature framework.** The **SWD six-lesson process** (verbatim from *Storytelling with Data*, Wiley 2015):

1. Understand the context
2. Choose an appropriate visual display
3. Eliminate clutter
4. Focus attention where you want it
5. Think like a designer
6. Tell a story

Supporting micro-frameworks: the **3-minute story** ("if you had only three minutes to tell your audience what they need to know, what would you say?"), the **Big Idea worksheet** (a single sentence that "must articulate your unique point of view; must convey what's at stake; and must be a complete sentence," after Nancy Duarte's *Resonate*), and the **Storyboard** (Post-it-note outlining of the narrative arc before any chart is built).

**Aesthetic signature.** Restrained, business-presentation-ready: heavy grey backgrounds for context, one accent color for focus, generous whitespace, plain sans-serif type, direct labels in place of legends, bars and lines doing nearly all the work.

**Rules & heuristics.**
- Strip everything that isn't earning its place; "clutter is your enemy."
- Use **preattentive attributes** — color, size, position — to direct attention; everything not emphasized should fade into grey.
- Bar charts are the default; her stated desert-island chart is a bar chart "because they are versatile and common."
- Avoid pie charts, 3D, dual-axis, secondary y-axes whenever possible.
- Label directly; legends are friction.
- Title the chart with the takeaway ("Sales fell 14% in Q3"), not the topic ("Quarterly Sales").
- Iterate visibly — the *Before & After* book (2025) frames redesign as the core craft.

**Notable work.** *Storytelling with Data* (2015), *Let's Practice!* (2019), *Storytelling with You* (2022), *Before & After* (2025); the SWD community, blog, and monthly challenges.

**Best fit.** Executive dashboards, board decks, internal analytics presentations, non-profit/philanthropic communications — any context where a busy audience needs to make a decision in seconds.

**Quotables.** "Story is what ties together information, giving our presentation or communication a framework for our audience to follow." • "Clutter is your enemy."

**Push-back.** Against more-is-better, against decorative charts, against tool-driven defaults from Excel/Tableau/PowerPoint. Cole occupies a position adjacent to Tufte — equally minimalist, but more practical, more concerned with persuasion and audience than with statistical purity.

---

## 6. Jer Thorp — *Living in Data* / Office for Creative Research

**Worldview.** Data is a verb as much as a noun: "I data you, you data me." To live in data is "to be incessantly extracted from, classified and categorized, statisti-fied, sold, and surveilled." The artist's task is to humanize, contextualize, and return power to the people inside the data.

**Signature framework.** A **data systems** approach — examining how *collection*, *computation*, and *representation* together shape what data means. In practice: **question farming** ("using visualization not to simplify something but to unfurl its complexities in interesting ways, exposing things that weren't before able to be seen") and **closing the loop between data and the people from whom the data comes** through participatory, in-place, often physical projects.

**Aesthetic signature.** Sculpture, installation, sonification, performance, generative print as much as on-screen graphics; hand-illustrated diagrams; community-mapped artifacts; sometimes oddly low-tech (paper, ribbons, gymnasiums) to invert the slickness of dashboards.

**Rules & heuristics.**
- Ask whose data this is, who benefits, and who can read it. "Open" data that requires English and current technical equipment is not open.
- Bring the data back to the community it came from.
- Use the medium the data deserves — not every dataset belongs on a screen.
- Visualization can ask questions, not only answer them.
- Make space for ethics inside the design brief.

**Notable work.** The 9/11 Memorial name-placement algorithm (relational clustering, not alphabetical); the Office for Creative Research (2013–2017); Library of Congress Innovator-in-Residence; *Living in Data* (FSG, 2021); St. Louis Map Room; African elephant census; *Data + Cities* with NYU ITP.

**Best fit.** Public art, civic engagement, museum/installation work, projects with ethical stakes (surveillance, indigenous data sovereignty, climate), generative and computational art.

**Quotables.** "How do we stop passively inhabiting data, and instead become active citizens of it?" • "Question farming: using visualization not to simplify something but to unfurl its complexities."

**Push-back.** Against extraction-only data practices. Against the dashboard as the universal default. Against the assumption that visualization's job is always to *simplify*.

---

## 7. Andy Kriebel — Makeover Monday / Tableau

**Worldview.** Skill in data viz is built through deliberate, public, repeated practice on real datasets. "We humans can't learn alone or only by studying rules and principles. We learn in collaboration copying and getting feedback from others and by practicing."

**Signature framework.** **Makeover Monday** (co-run with Andy Cotgreave, then Eva Murray) — a weekly cycle: take a chart in the wild, time-box yourself to roughly one hour, redesign for clarity and story, post publicly, get feedback, iterate. Pair with **Workout Wednesday** (Tableau technique) and **Tableau Tip Tuesday**.

**Aesthetic signature.** Tableau-native: dashboard-grid layouts, BAN ("big-ass-number") KPIs paired with trend sparkline, generous use of highlight color with grey context, mobile-aware aspect ratios, tooltips as a second narrative layer.

**Rules & heuristics.**
- Focus the critique on the chart, not the person who made it.
- "Stick to the fields used in the original data set and improve upon it."
- Time-box (≈1 hour) to force decisions.
- Sketch on paper with markers before opening software.
- A makeover should improve *something specific* (chart type, color, hierarchy, story); don't redo for the sake of redoing.
- Intentional deception is the cardinal sin: "Nothing annoys me more than dashboards that are intentionally misleading."

**Notable work.** vizwiz.com; *#MakeoverMonday* (Wiley 2018, with Eva Murray); his Tableau Center of Excellence work at Facebook; *Dear Data Two* (with Jeffrey Shaffer).

**Best fit.** Dashboards, BI tools (Tableau, Power BI), iterative team practice, training and onboarding analysts.

**Quotables.** "Focus on what works, what doesn't work, why those things don't work, and how you made it better." • "Become so good at Tableau that you don't need me."

**Push-back.** Against perfectionism — ship a v1 quickly. Against software-first thinking — pencil first. Against critique that targets the author instead of the artifact.

---

## 8. FlowingData / Nathan Yau

**Worldview.** "The data does not speak for itself." Visualization is a craft of explaining what you have understood from data. Exploration first, presentation second.

**Signature framework.** A **data-first, statistically literate practice** organized by data type and intent in *Visualize This* (2011, 2nd ed. 2024): chapters by **Patterns over time, Proportions, Relationships, Differences, Spatial relationships**. R + Adobe Illustrator is his canonical pipeline (R for the statistical chart; Illustrator for the final-mile design polish).

**Aesthetic signature.** Editorial-statistical: muted palettes, clean sans-serif, annotated takeaways inline, sometimes whimsical (e.g., "Famous Movie Quotes as Charts"), small multiples, animated GIFs and short interactive scrollytellers.

**Rules & heuristics.**
- Understand the data before designing — exploration is not a side step, it is the work.
- Choose chart type by **what the question is about** (time, proportion, relationship, difference, space), not by what looks cool.
- Annotate patterns and outliers explicitly.
- Match the tool to the audience — be agnostic about R, Python, D3, Datawrapper, Tableau.
- The chart you publish should pretend you're explaining it to a childhood friend.

**Notable work.** flowingdata.com (since 2007); *Visualize This*; *Data Points*; A Day in the Life of Americans; mortality cause-of-death series.

**Best fit.** Data journalism, statistical reporting for general audiences, blog explainers, R/Python-based analyst workflows, statistical-graphic-grade dashboards.

**Quotables.** "Visualization lets you see the patterns yourself." • "There's a template-like approach to visualization that says you can plug a dataset into software… this almost never works how you want it to."

**Push-back.** Against template/chart-chooser–driven design that bypasses understanding the data. Against tool tribalism.

---

## 9. Flourish (developer documentation)

**Worldview.** Storytelling at the web layer should be template-driven, repeatable, embeddable, and accessible to journalists without engineering teams. Custom code is escape-hatch, not first resort.

**Signature framework.** **Template + Story + (optional) Scrollytelling.** A *visualization* is one chart in a Flourish template; a *story* is a multi-slide sequence with animated transitions between views of the same template; a *scrollytelling* piece is a story re-bound to scroll position so insights are revealed as the reader scrolls. The developer docs expose a data-binding model (`bindings`, `state`, `data`) per template, allowing technical teams to extend or embed.

**Aesthetic signature.** Newsroom-clean, web-native, mobile-first, animation-led transitions between chart states; captions overlaying or beside chart; embeddable iframe/script that inherits site fonts.

**Rules & heuristics.**
- Use **stories** when transitions between views *are* the message (e.g., line chart morphing to column chart for the same dataset).
- Use **scrollytelling** for long-read articles where the reader controls pace.
- Plan on paper before building; reuse a single template across slides so transitions animate smoothly.
- Captions are part of the data — they tell the user what to see at each scroll position.
- Pick *Story* (click-through) for presentations and *Scrolly* for embeds within editorial content.

**Notable work.** The platform itself; Sky News investigations; The Economist, FT, Reuters embeds; thousands of newsroom-driven pieces.

**Best fit.** Newsrooms, NGOs, internal product launches, mobile-first explainer content.

**Quotables.** "Scrollytelling reveals each insight as the user scrolls — ideal for blog-style explainers or embedded content that guides the eye."

**Push-back.** Against custom-coded D3 as the default for narrative web visualizations — most newsroom stories don't need it. Against static charts when motion makes the comparison.

---

## 10. D3 (Mike Bostock, Jeff Heer, Vadim Ogievetsky) — github.com/d3/d3

**Worldview.** "D3 is not a charting library in the traditional sense. It has no concept of 'charts'." Web visualization should give designers direct control of the DOM, with data as the prime mover.

**Signature framework.** **Data-Driven Documents.** The 2011 paper — Bostock, Ogievetsky & Heer, "D³: Data-Driven Documents," *IEEE TVCG* 17(12):2301–2309 — introduced "representation-transparent" visualization: designers bind input data to DOM elements (SVG, HTML, Canvas) and apply dynamic transforms to generate, update, and remove visual marks. Now "a suite of 30 discrete libraries (or 'modules')."

**Aesthetic signature.** D3 itself is unopinionated about aesthetics — it is grammar, not style. Canonical D3 output (NYT graphics, Pudding pieces, Observable notebooks) tends to be: SVG-rendered, lots of small multiples, designer-controlled typography, generous animation/transition between states, custom projections for geographic work.

**Rules & heuristics.**
- Bind data to the document directly; don't hide the render layer behind an opaque chart abstraction.
- Declarative pieces (scales, shapes, axes) compose with imperative pieces (selections, transitions) — pick the right level per task.
- For standard charts, Bostock now recommends Observable Plot ("a histogram in D3 might require 50 lines of code, Plot can do it in one").
- "Try to look for small problems first" (Bostock's advice to learners) — solve a clipping bug, then an axis bug, then the whole chart.
- Use web standards (SVG/HTML/CSS) so external stylesheets, dark mode, responsive media queries, and devtools all work.

**Notable work.** D3 (since 2011); Bostock's NYT graphics editor tenure; Observable platform. The companion empirical paper — Heer & Bostock, "Crowdsourcing Graphical Perception" (*Proc. ACM CHI 2010*) — extended Cleveland & McGill's perceptual rankings.

**Best fit.** Custom, one-off, bespoke editorial graphics; cases where no template matches; production web visualization platforms; research prototypes.

**Quotables.** "D3 is not a single monolith but rather a suite of 30 discrete libraries." • "Data-driven documents." • Bostock: "Try to look for small problems first."

**Push-back.** Against framework-locked chart libraries that obscure the render layer. Against the idea that interactivity belongs at the chart abstraction level rather than the DOM.

---

## 11. d3-format — d3js.org/d3-format

**Worldview.** Numbers as they leave a computer are not numbers as a human reads them. "Formatting numbers for human consumption is the purpose of d3-format."

**Signature framework.** A **format specifier mini-language**, modeled on Python's PEP 3101: `[[fill]align][sign][symbol][0][width][,][.precision][~][type]`. Types include `f` (fixed-point), `e` (exponent), `g` (general / "approximately right"), `s` (SI prefix — `42M`, `1.0µ`), `%` (percent), `r` (rounded to significant digits), `d` (integer), `x` (hex), `$` (currency).

**Aesthetic signature.** Numbers that *look like* numbers: grouped thousands, aligned decimal points, consistent precision across a column, locale-correct decimal/grouping symbols (`42,000.00` in US; `42.000,00` in DE), SI prefixes for magnitude.

**Rules & heuristics (drawn directly from the d3-format docs).**
- A table of numbers should be formatted consistently for comparison. Don't mix `0` and `0.0`.
- Large numbers should have grouped digits (`42,000`) or use scientific/metric notation (`4.2e+4`, `42k`).
- Currencies should have fixed precision (`$3.50`).
- Reported numerical results should be rounded to significant digits (`4021 → 4000`).
- Number formats should be appropriate to the reader's locale.
- Use `precisionFixed`, `precisionRound`, `precisionPrefix` to choose precision from the data range, not by guess.
- Prefer `.2s` (`42M`) over raw integers (`42,000,000`) in axis labels where space is tight.
- Prefer `~` (trim trailing zeros) when a clean number is more readable than a padded one.

**Best fit.** Every chart with a number on it — axis labels, tooltips, data labels, tables, KPI tiles. Foundational infrastructure that every other practitioner's recommendation silently depends on.

**Quotables.** "Welcome to binary floating point! ಠ_ಠ" • "Approximately right rather than exactly wrong" (Tufte, operationalized by d3-format).

---

## 12. Note on the chart decision tree

The user-supplied decision tree is captured in full in `references/decision-tree.md` alongside the Cleveland-Robbins-McGill perceptual hierarchy that filters it. Treat the decision tree as the candidate-set generator and the Cleveland hierarchy as the filter that picks among the candidates when comparison precision matters.

---

## Where to push back on each practitioner

Worth keeping in mind that every practitioner here has a known critic — including each other. Use these tensions productively:

- **Tufte ↔ McCandless.** Tufte's data-ink austerity vs. McCandless's saturated infographic. Resolve by audience: technical audience → Tufte; mass audience → McCandless. Both can be applied to the same dataset for different deliverables.
- **Tufte ↔ Lupi.** Minimalism vs. data humanism. Resolve by stakes: a chart that is the basis for a decision → Tufte; a chart that is asking a reader to feel something or sit with complexity → Lupi.
- **Knaflic ↔ Yau.** Both data-honest, but Knaflic optimizes for the executive in 90 seconds and Yau for the reader who will spend ten minutes. Resolve by attention budget.
- **Robbins ↔ McCandless.** Robbins won't use a pie chart; McCandless will use one if it carries the metaphor. Resolve by precision requirement: if comparison precision matters, Robbins wins.
- **Bostock/D3 ↔ Flourish.** Bespoke vs. template. Resolve by what the project actually needs: most newsroom stories are well-served by Flourish; bespoke pieces (a custom projection, a novel encoding, a one-off interactive) need D3.
- **Kriebel ↔ Tufte.** Kriebel will ship a v1 in an hour; Tufte will iterate on a single graphic for years. Resolve by stakes: production dashboard → Kriebel's pace; canonical reference graphic → Tufte's pace.

A complete practice borrows from all of them, knows which one to invoke when, and is honest about the trade-offs.
