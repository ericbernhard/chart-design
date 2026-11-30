# Metric playbook

Use this page when someone names a business metric ("chart our win rate", "show NRR by segment") instead of a data shape. Each entry gives the definition, the chart that answers the metric's usual question, one alternative, the way it most often gets charted badly, and how to show it as a KPI tile. Every entry links a ready-to-edit spec in [`assets/metrics/`](../assets/metrics/) with made-up data: copy it, swap in real rows, rewrite the title to the real takeaway, and render.

```bash
cp assets/metrics/win-rate.json my-chart.json      # edit data, title, subtitle, period
python3 scripts/render.py my-chart.json -o my-chart.html
```

The picks follow [`decision-tree.md`](decision-tree.md) and [`rules-framework.md`](rules-framework.md). Two house rules shape many of them:

- **Rate, retention and money axes start at zero.** If the data looks flat from zero, that is the honest picture; change the chart (a bullet against a target, a bar of the change) rather than clip the axis.
- **No "Other" bucket bigger than the named series.** Show every entry in a ranked single-hue bar, or drop the bucket and say "top N shown" in the subtitle.

**KPI tile** lines read `format · good direction · compare to`. Formats are the spec's: `int`, `si`, `pct`, or currency (`{"kind": "si", "prefix": "$"}`). Show the change as ▲/▼ with a sign, in `positive` when it moves the good way and `negative` when it doesn't.

## Index

| Metric | Area | Chart | Good direction | Spec |
|---|---|---|---|---|
| [Bookings vs quota](#bookings-vs-quota) | Sales | Bullet | Up | [bookings-vs-quota](../assets/metrics/bookings-vs-quota.json) |
| [Pipeline by stage](#pipeline-by-stage) | Sales | Bar | Up (late stages) | [pipeline-by-stage](../assets/metrics/pipeline-by-stage.json) |
| [Pipeline coverage](#pipeline-coverage) | Sales | Bullet | Up | [pipeline-coverage](../assets/metrics/pipeline-coverage.json) |
| [Win rate](#win-rate) | Sales | Line | Up | [win-rate](../assets/metrics/win-rate.json) |
| [Average deal size (ACV)](#average-deal-size-acv) | Sales | Histogram | Up | [average-deal-size](../assets/metrics/average-deal-size.json) |
| [Sales cycle length](#sales-cycle-length) | Sales | Box plot | Down | [sales-cycle-length](../assets/metrics/sales-cycle-length.json) |
| [Stage conversion](#stage-conversion) | Sales | Grouped bar | Up | [stage-conversion](../assets/metrics/stage-conversion.json) |
| [Quota attainment by rep](#quota-attainment-by-rep) | Sales | Bullet | Up | [quota-attainment-by-rep](../assets/metrics/quota-attainment-by-rep.json) |
| [Net new + expansion bookings](#net-new--expansion-bookings) | Sales | Stacked bar (horizontal) | Up | [net-new-expansion-bookings](../assets/metrics/net-new-expansion-bookings.json) |
| [Forecast vs actual](#forecast-vs-actual) | Sales | Dot plot | Small gap | [forecast-vs-actual](../assets/metrics/forecast-vs-actual.json) |
| [Pipeline created by source](#pipeline-created-by-source) | Sales | Bar | Up | [pipeline-created-by-source](../assets/metrics/pipeline-created-by-source.json) |
| [Win/loss reasons](#winloss-reasons) | Sales | Bar | n/a (mix) | [win-loss-reasons](../assets/metrics/win-loss-reasons.json) |
| [Deal slippage](#deal-slippage) | Sales | Percent stacked bar | Down | [deal-slippage](../assets/metrics/deal-slippage.json) |
| [Rep activity vs meetings](#rep-activity-vs-meetings) | Sales | Scatter | Up (meetings) | [rep-activity-vs-meetings](../assets/metrics/rep-activity-vs-meetings.json) |
| [MQLs by channel](#mqls-by-channel) | Marketing | Small multiples | Up | [mqls-by-channel](../assets/metrics/mqls-by-channel.json) |
| [MQL to SQL conversion](#mql-to-sql-conversion) | Marketing | Lollipop | Up | [mql-to-sql-conversion](../assets/metrics/mql-to-sql-conversion.json) |
| [Full-funnel conversion](#full-funnel-conversion) | Marketing | Funnel | Up | [full-funnel-conversion](../assets/metrics/full-funnel-conversion.json) |
| [CAC by channel](#cac-by-channel) | Marketing | Bar | Down | [cac-by-channel](../assets/metrics/cac-by-channel.json) |
| [CAC payback](#cac-payback) | Marketing | Slope | Down | [cac-payback](../assets/metrics/cac-payback.json) |
| [Marketing-sourced pipeline share](#marketing-sourced-pipeline-share) | Marketing | Percent stacked area | Up | [marketing-sourced-pipeline-share](../assets/metrics/marketing-sourced-pipeline-share.json) |
| [Campaign spend vs pipeline](#campaign-spend-vs-pipeline) | Marketing | Scatter | Up (pipeline per $) | [campaign-spend-vs-pipeline](../assets/metrics/campaign-spend-vs-pipeline.json) |
| [Campaign ROI](#campaign-roi) | Marketing | Bar (signed) | Up | [campaign-roi](../assets/metrics/campaign-roi.json) |
| [Website traffic by source](#website-traffic-by-source) | Marketing | Stacked area | Up | [website-traffic-by-source](../assets/metrics/website-traffic-by-source.json) |
| [Email engagement by send time](#email-engagement-by-send-time) | Marketing | Heatmap | Up | [email-engagement-by-send-time](../assets/metrics/email-engagement-by-send-time.json) |
| [Webinar registered vs attended](#webinar-registered-vs-attended) | Marketing | Grouped bar | Up (attend rate) | [webinar-registered-vs-attended](../assets/metrics/webinar-registered-vs-attended.json) |
| [Cost per lead](#cost-per-lead) | Marketing | Multi-line | Down | [cost-per-lead](../assets/metrics/cost-per-lead.json) |
| [Lead velocity rate](#lead-velocity-rate) | Marketing | Bar (signed) | Up | [lead-velocity](../assets/metrics/lead-velocity.json) |
| [Net revenue retention (NRR)](#net-revenue-retention-nrr) | Operations | Bullet | Up | [nrr](../assets/metrics/nrr.json) |
| [Gross revenue retention (GRR)](#gross-revenue-retention-grr) | Operations | Bar (monthly losses) | Up (losses down) | [grr](../assets/metrics/grr.json) |
| [Logo churn](#logo-churn) | Operations | Bar | Down | [logo-churn](../assets/metrics/logo-churn.json) |
| [Cohort retention](#cohort-retention) | Operations | Heatmap | Up | [cohort-retention](../assets/metrics/cohort-retention.json) |
| [ARR bridge](#arr-bridge) | Operations | Bar (signed movements) | Up (net) | [arr-bridge](../assets/metrics/arr-bridge.json) |
| [Ticket volume and backlog](#ticket-volume-and-backlog) | Operations | Multi-line | Down (backlog) | [ticket-volume-backlog](../assets/metrics/ticket-volume-backlog.json) |
| [First response time](#first-response-time) | Operations | Histogram | Down | [first-response-time](../assets/metrics/first-response-time.json) |
| [Resolution time vs SLA](#resolution-time-vs-sla) | Operations | Bullet | Up | [resolution-time-vs-sla](../assets/metrics/resolution-time-vs-sla.json) |
| [CSAT / NPS](#csat--nps) | Operations | Percent stacked bar | Up | [csat-nps](../assets/metrics/csat-nps.json) |
| [Time to value](#time-to-value) | Operations | Ridgeline | Down | [time-to-value](../assets/metrics/time-to-value.json) |
| [Implementation timeline](#implementation-timeline) | Operations | Gantt | On time | [implementation-timeline](../assets/metrics/implementation-timeline.json) |
| [Team capacity / utilization](#team-capacity--utilization) | Operations | Heatmap | Near target | [team-utilization](../assets/metrics/team-utilization.json) |
| [DSO / AR aging](#dso--ar-aging) | Operations | Stacked bar | Down | [dso-ar-aging](../assets/metrics/dso-ar-aging.json) |

---

## Sales

### Bookings vs quota

- **Definition:** Closed-won bookings in the period against the quota for it. `attainment = bookings / quota`.
- **Question it answers:** Which teams will make the number, and by how much is each one short?
- **Chart:** [Bullet](type-bullet.md). The bar is bookings from zero, the tick is quota, the bands show how far off each team is. `shared_scale: true` because every row is in dollars.
- **Also works:** [Bar](type-bar.md) of attainment % per team, sorted.
- **Don't:** use a gauge or dial per team, or show attainment % alone: 64% of a $700k quota and 64% of a $70k quota are not the same problem.
- **KPI tile:** currency · up · target (quota), with % attainment as the change line.
- **Spec:** [bookings-vs-quota.json](../assets/metrics/bookings-vs-quota.json) · [rendered](../assets/metrics/bookings-vs-quota.html)

### Pipeline by stage

- **Definition:** Open pipeline value sitting in each stage on a given date. `sum(open opportunity ARR) by current stage`.
- **Question it answers:** Is the pipeline weighted toward deals that can close soon, or stuck at the top?
- **Chart:** [Bar](type-bar.md), horizontal, `sort: "none"` so stages stay in process order.
- **Also works:** [Stacked bar](type-stacked-bar.md) with one bar per close quarter and stages as parts.
- **Don't:** draw it as a funnel. A snapshot of open deals by stage is not a conversion path, and the funnel shape implies each stage feeds the next. Don't sort by value either; stage order is the axis.
- **KPI tile:** currency · up · prior period (same day last quarter).
- **Spec:** [pipeline-by-stage.json](../assets/metrics/pipeline-by-stage.json) · [rendered](../assets/metrics/pipeline-by-stage.html)

### Pipeline coverage

- **Definition:** Open pipeline that closes in a period divided by the quota still to close in it. `coverage = pipeline closing in period / remaining quota`.
- **Question it answers:** Is there enough pipeline to make next quarter's number?
- **Chart:** [Bullet](type-bullet.md) with the coverage rule (here 3x) as the target tick and bands for under 2x, 2-3x, 3x+.
- **Also works:** [Bar](type-bar.md) of coverage by team, with the rule stated in the subtitle.
- **Don't:** divide by the full quota after the quarter has started (it overstates the gap), or mix pipeline from all close dates into one ratio.
- **KPI tile:** `{"kind": "fixed1", "suffix": "x"}` · up · target (3x).
- **Spec:** [pipeline-coverage.json](../assets/metrics/pipeline-coverage.json) · [rendered](../assets/metrics/pipeline-coverage.html)

### Win rate

- **Definition:** Share of closed deals that were won. `won / (won + lost)` for deals closed in the period.
- **Question it answers:** Are we converting more of the deals we work?
- **Chart:** [Line](type-line.md) by quarter with the default zero floor: one rate over time, and the zero floor keeps 21% to 29% from looking like a tripling.
- **Also works:** [Grouped bar](type-grouped-bar.md) by segment, this year vs last.
- **Don't:** average each rep's win rate (a rep with 3 deals weighs as much as one with 60), count open deals in the denominator, or start the axis at 20%.
- **KPI tile:** pct · up · prior period.
- **Spec:** [win-rate.json](../assets/metrics/win-rate.json) · [rendered](../assets/metrics/win-rate.html)

### Average deal size (ACV)

- **Definition:** First-year contract value of won new-business deals. `average ACV = sum(ACV) / count(won deals)`; report the median beside it.
- **Question it answers:** What does a typical deal look like, and how much do a few large deals move the average?
- **Chart:** [Histogram](type-histogram.md) of every won deal, with the median line and the average as the `threshold`. Deal sizes are skewed; the shape is the point.
- **Also works:** [Box plot](type-box-plot.md) by segment.
- **Don't:** report the mean alone. Two large deals can lift the average 20% while the typical deal shrinks.
- **KPI tile:** currency · up · prior period (show median and mean together).
- **Spec:** [average-deal-size.json](../assets/metrics/average-deal-size.json) · [rendered](../assets/metrics/average-deal-size.html)

### Sales cycle length

- **Definition:** Days from opportunity created to closed-won. `cycle = close date - created date`, per won deal.
- **Question it answers:** How long do deals take, and how predictable is that by segment?
- **Chart:** [Box plot](type-box-plot.md) by segment with `show_points: true`. Medians and spread both matter for forecasting.
- **Also works:** [Strip plot](type-strip.md) when there are fewer than ~30 deals per segment.
- **Don't:** chart the average cycle on a bar. One stalled deal adds weeks to the mean, and the bar hides how wide the range is.
- **KPI tile:** int (days, median) · down · prior period.
- **Spec:** [sales-cycle-length.json](../assets/metrics/sales-cycle-length.json) · [rendered](../assets/metrics/sales-cycle-length.html)

### Stage conversion

- **Definition:** Share of opportunities that move from each stage to the next. `rate = entered next stage / entered this stage`, per cohort of deals.
- **Question it answers:** Which step in the sales process is leaking more than it used to?
- **Chart:** [Grouped bar](type-grouped-bar.md), horizontal, one cluster per step, this year vs last, `sort: "none"`.
- **Also works:** [Funnel](type-funnel.md) for a single cohort's counts.
- **Don't:** multiply the step rates into one end-to-end number and chart only that; it hides which step broke.
- **KPI tile:** pct · up · last year (for the weakest step).
- **Spec:** [stage-conversion.json](../assets/metrics/stage-conversion.json) · [rendered](../assets/metrics/stage-conversion.html)

### Quota attainment by rep

- **Definition:** Each rep's bookings as a share of their quota for the same period. `attainment = rep bookings / rep quota`.
- **Question it answers:** How many reps are on plan, and who needs help?
- **Chart:** [Bullet](type-bullet.md), one row per rep, target tick at 100%, `shared_scale: true`, size `doc-tall`. The 100% line is what makes the chart readable.
- **Also works:** [Bar](type-bar.md) sorted descending, with "100% = quota" in the subtitle.
- **Don't:** rank reps by raw bookings when quotas differ, or average attainment across reps as the team number (use team bookings / team quota).
- **KPI tile:** int (reps at or above quota, "5 of 12") · up · prior period.
- **Spec:** [quota-attainment-by-rep.json](../assets/metrics/quota-attainment-by-rep.json) · [rendered](../assets/metrics/quota-attainment-by-rep.html)

### Net new + expansion bookings

- **Definition:** Closed-won bookings split into new customers and growth from existing ones. `total = new business + expansion`.
- **Question it answers:** Where is growth coming from, and is the total still rising?
- **Chart:** [Stacked bar](type-stacked-bar.md), **horizontal**, one bar per quarter, `sort: "none"`. One stacked horizontal bar per period shows the total and the split at once; the focal part sits on the baseline.
- **Also works:** [Percent stacked bar](type-percent-stacked-bar.md) when only the mix matters.
- **Don't:** put new and expansion in side-by-side columns. The total disappears, and the reader has to add the bars in their head.
- **KPI tile:** currency · up · last year (same quarter).
- **Spec:** [net-new-expansion-bookings.json](../assets/metrics/net-new-expansion-bookings.json) · [rendered](../assets/metrics/net-new-expansion-bookings.html)

### Forecast vs actual

- **Definition:** The forecast called at a fixed point in the quarter against what closed. `accuracy = actual / forecast - 1`.
- **Question it answers:** Can we trust the forecast, and when did it miss?
- **Chart:** [Dot plot](type-dot-plot.md) with two dots per quarter (forecast, actual), `zero: true`, `sort: "none"`. The gap line between the dots is the miss.
- **Also works:** [Grouped bar](type-grouped-bar.md) of forecast and actual per quarter.
- **Don't:** compare against the latest forecast (it converges to the actual by definition), or plot the error % on an axis that doesn't include zero.
- **KPI tile:** pct (forecast accuracy) · small gap either way · prior period.
- **Spec:** [forecast-vs-actual.json](../assets/metrics/forecast-vs-actual.json) · [rendered](../assets/metrics/forecast-vs-actual.html)

### Pipeline created by source

- **Definition:** New pipeline value created in the period, by the source that generated the opportunity. `sum(new opportunity ARR) by source`.
- **Question it answers:** Which sources feed the pipeline?
- **Chart:** [Bar](type-bar.md), sorted, every source shown. Eight sources fit as ranked bars with no bucket.
- **Also works:** [Stacked area](type-stacked-area.md) by month when the trend of the total matters.
- **Don't:** use an 8-slice pie, or fold the small sources into an "Other" bar that ends up bigger than the leader.
- **KPI tile:** currency · up · prior period.
- **Spec:** [pipeline-created-by-source.json](../assets/metrics/pipeline-created-by-source.json) · [rendered](../assets/metrics/pipeline-created-by-source.html)

### Win/loss reasons

- **Definition:** Closed deals counted by their primary win or loss reason. `count(closed-lost) by primary reason`.
- **Question it answers:** Why are we losing, and what would fix the most deals?
- **Chart:** [Bar](type-bar.md), sorted, every reason shown, n in the subtitle.
- **Also works:** [Grouped bar](type-grouped-bar.md) by segment for the top reasons.
- **Don't:** let "Other" or "Unknown" become the biggest bar; that is a picklist problem to fix before charting. Don't use a pie.
- **KPI tile:** pct (share of losses from the top reason) · down · prior period.
- **Spec:** [win-loss-reasons.json](../assets/metrics/win-loss-reasons.json) · [rendered](../assets/metrics/win-loss-reasons.html)

### Deal slippage

- **Definition:** Share of deals committed for a period whose close date moved to a later period. `slipped / deals in commit at period start`.
- **Question it answers:** Is the forecast getting less reliable because deals keep moving?
- **Chart:** [Percent stacked bar](type-percent-stacked-bar.md), one bar per quarter, slipped as the focal part on the baseline. Two parts keep the focus clean; put the lost share in the subtitle.
- **Also works:** [Line](type-line.md) of the slip rate by quarter.
- **Don't:** count each push as a separate slip (one deal pushed three times inflates the rate), or chart slipped dollars without the base they come from.
- **KPI tile:** pct · down · prior period.
- **Spec:** [deal-slippage.json](../assets/metrics/deal-slippage.json) · [rendered](../assets/metrics/deal-slippage.html)

### Rep activity vs meetings

- **Definition:** Logged activities (calls, emails) per rep against meetings booked, per week. `meetings per 100 activities` is the efficiency ratio.
- **Question it answers:** Does more activity book more meetings, and who books efficiently?
- **Chart:** [Scatter](type-scatter.md), one dot per rep, `trend: true`. The correlation (or lack of it) is the message.
- **Also works:** [Bar](type-bar.md) of meetings per 100 activities, sorted.
- **Don't:** rank reps by activity count; it rewards volume, not results. Don't put activities and meetings on a dual-axis chart.
- **KPI tile:** int (meetings per rep per week) · up · prior period.
- **Spec:** [rep-activity-vs-meetings.json](../assets/metrics/rep-activity-vs-meetings.json) · [rendered](../assets/metrics/rep-activity-vs-meetings.html)

---

## Marketing

### MQLs by channel

- **Definition:** Marketing-qualified leads created per period, by source channel. `count(MQL) by channel, month`.
- **Question it answers:** Which channels are growing or shrinking as lead sources?
- **Chart:** [Small multiples](type-small-multiples.md), one panel per channel on a shared scale, the channel in the title as `focus`.
- **Also works:** [Multi-line](type-multi-line.md) with up to five channels.
- **Don't:** stack eight channels in one area chart (only the bottom band reads true), or let each panel pick its own y scale.
- **KPI tile:** int · up · prior period.
- **Spec:** [mqls-by-channel.json](../assets/metrics/mqls-by-channel.json) · [rendered](../assets/metrics/mqls-by-channel.html)

### MQL to SQL conversion

- **Definition:** Share of MQLs that sales accepts as SQLs within a fixed window. `SQLs from MQL cohort / MQLs in cohort`.
- **Question it answers:** Which channels send leads sales actually wants?
- **Chart:** [Lollipop](type-lollipop.md), sorted, zero-based. Seven rates read cleanly with less ink than bars.
- **Also works:** [Bar](type-bar.md).
- **Don't:** average channel rates to get the overall rate (weight by MQL volume), or mix cohorts by using this month's SQLs over this month's MQLs.
- **KPI tile:** pct · up · prior period.
- **Spec:** [mql-to-sql-conversion.json](../assets/metrics/mql-to-sql-conversion.json) · [rendered](../assets/metrics/mql-to-sql-conversion.html)

### Full-funnel conversion

- **Definition:** How many of one cohort of leads reach each later stage. `stage rate = count at stage / count at previous stage`.
- **Question it answers:** Where in the funnel do we lose the most?
- **Chart:** [Funnel](type-funnel.md), one cohort, counts plus the step rate the type prints.
- **Also works:** [Sankey](type-sankey.md) when you need the exits (disqualified, nurture, lost) as flows.
- **Don't:** start at website visitors; every later stage becomes a sliver. Don't mix cohorts (this month's leads over this month's wins).
- **KPI tile:** pct (lead to closed-won) · up · prior cohort.
- **Spec:** [full-funnel-conversion.json](../assets/metrics/full-funnel-conversion.json) · [rendered](../assets/metrics/full-funnel-conversion.html)

### CAC by channel

- **Definition:** Sales and marketing cost to win one new customer, by channel. `CAC = (program spend + attributed S&M cost) / new customers`.
- **Question it answers:** Which channels buy customers cheaply?
- **Chart:** [Bar](type-bar.md), sorted, currency format, blended CAC in the subtitle.
- **Also works:** [Scatter](type-scatter.md) of CAC against ACV by channel.
- **Don't:** report a blended CAC alone (the mix hides a channel that costs 6x), leave sales cost out of the numerator, or average channel CACs without weighting.
- **KPI tile:** currency · down · prior period.
- **Spec:** [cac-by-channel.json](../assets/metrics/cac-by-channel.json) · [rendered](../assets/metrics/cac-by-channel.html)

### CAC payback

- **Definition:** Months of gross margin from a new customer needed to recover their acquisition cost. `payback = CAC / (monthly revenue per customer x gross margin)`.
- **Question it answers:** How long until a new customer pays back, and is it getting longer?
- **Chart:** [Slope](type-slope.md), one line per segment, last year vs this year, zero-based scale.
- **Also works:** [Line](type-line.md) of blended payback by quarter.
- **Don't:** compute it on revenue instead of gross margin (it flatters by 20-30%), or show one blended number when segments diverge.
- **KPI tile:** int (months) · down · last year.
- **Spec:** [cac-payback.json](../assets/metrics/cac-payback.json) · [rendered](../assets/metrics/cac-payback.html)

### Marketing-sourced pipeline share

- **Definition:** Share of new pipeline whose opportunity source is marketing. `marketing-sourced pipeline / all new pipeline`.
- **Question it answers:** How much of the pipeline does marketing create, and is that share growing?
- **Chart:** [Percent stacked area](type-percent-stacked-area.md) with marketing as the focal band on the baseline.
- **Also works:** [Stacked bar](type-stacked-bar.md) by quarter when the total matters too.
- **Don't:** count "influenced" pipeline as "sourced" (it double-counts deals sales sourced), or chart the share without saying the total grew or shrank.
- **KPI tile:** pct · up · last year.
- **Spec:** [marketing-sourced-pipeline-share.json](../assets/metrics/marketing-sourced-pipeline-share.json) · [rendered](../assets/metrics/marketing-sourced-pipeline-share.html)

### Campaign spend vs pipeline

- **Definition:** Each campaign's program spend against the pipeline attributed to it. `pipeline per $ = pipeline / spend`.
- **Question it answers:** Which campaigns return more pipeline than their spend predicts?
- **Chart:** [Scatter](type-scatter.md), one dot per campaign, `trend: true`, outliers labelled. Distance above or below the trend line is the story.
- **Also works:** [Bar](type-bar.md) of pipeline per $ spent, sorted.
- **Don't:** use a dual-axis bar-and-line of spend and pipeline by campaign; the two scales are arbitrary and invent a relationship.
- **KPI tile:** `{"kind": "fixed1", "suffix": "x"}` (pipeline / spend) · up · prior period.
- **Spec:** [campaign-spend-vs-pipeline.json](../assets/metrics/campaign-spend-vs-pipeline.json) · [rendered](../assets/metrics/campaign-spend-vs-pipeline.html)

### Campaign ROI

- **Definition:** Return on program spend from closed-won revenue. `ROI = (attributed closed-won ARR - spend) / spend`.
- **Question it answers:** Which campaign types made money and which lost it?
- **Chart:** [Bar](type-bar.md), horizontal, sorted; negatives grow left from zero, so a losing channel is obvious.
- **Also works:** [Lollipop](type-lollipop.md).
- **Don't:** compute ROI on pipeline instead of closed-won (pipeline is not revenue), or clip the axis at zero and hide a negative.
- **KPI tile:** pct · up · prior period.
- **Spec:** [campaign-roi.json](../assets/metrics/campaign-roi.json) · [rendered](../assets/metrics/campaign-roi.html)

### Website traffic by source

- **Definition:** Website sessions per period by traffic source. `count(sessions) by source, month`.
- **Question it answers:** Is traffic growing, and which source drives the growth?
- **Chart:** [Stacked area](type-stacked-area.md) with five sources, the growing source focal on the baseline. The total is the headline; the focal band reads accurately.
- **Also works:** [Multi-line](type-multi-line.md) when each source's own trend matters more than the total.
- **Don't:** stack more than six sources (group the long tail and say so), or put the source you are making a claim about anywhere but the baseline.
- **KPI tile:** si · up · last year (same month).
- **Spec:** [website-traffic-by-source.json](../assets/metrics/website-traffic-by-source.json) · [rendered](../assets/metrics/website-traffic-by-source.html)

### Email engagement by send time

- **Definition:** Click-through rate by the day and hour an email was sent. `CTR = unique clicks / delivered`.
- **Question it answers:** When should we send?
- **Chart:** [Heatmap](type-heatmap.md), days as rows, hours as columns, both `sort: "none"`, values printed.
- **Also works:** [Grouped bar](type-grouped-bar.md) of click rate by send hour, weekdays vs weekend.
- **Don't:** use open rate; privacy features fire opens automatically. Don't use a rainbow ramp, and don't sort the hours by value.
- **KPI tile:** `{"kind": "pct", "precision": 1}` · up · prior period.
- **Spec:** [email-engagement-by-send-time.json](../assets/metrics/email-engagement-by-send-time.json) · [rendered](../assets/metrics/email-engagement-by-send-time.html)

### Webinar registered vs attended

- **Definition:** Registrants and live attendees per webinar. `attendance rate = attended / registered`.
- **Question it answers:** Are more registrations turning into more attendees?
- **Chart:** [Grouped bar](type-grouped-bar.md), registered and attended side by side per webinar, `sort: "none"` to keep date order.
- **Also works:** [Dot plot](type-dot-plot.md) with two dots per webinar.
- **Don't:** stack attended on top of registered (attendees are a subset, so the stack double-counts), or show registrations alone.
- **KPI tile:** pct (attendance rate) · up · prior period.
- **Spec:** [webinar-registered-vs-attended.json](../assets/metrics/webinar-registered-vs-attended.json) · [rendered](../assets/metrics/webinar-registered-vs-attended.html)

### Cost per lead

- **Definition:** Program spend divided by new leads, by channel. `CPL = spend / new leads`.
- **Question it answers:** Which channels produce leads cheaply, and is that changing?
- **Chart:** [Multi-line](type-multi-line.md), four paid channels by quarter, the changing one focal, zero-based.
- **Also works:** [Bar](type-bar.md) of the latest quarter, sorted.
- **Don't:** celebrate CPL alone. Cheap leads that never convert cost more per customer; pair CPL with conversion or CAC (the annotation in the spec does this).
- **KPI tile:** currency · down · prior period.
- **Spec:** [cost-per-lead.json](../assets/metrics/cost-per-lead.json) · [rendered](../assets/metrics/cost-per-lead.html)

### Lead velocity rate

- **Definition:** Month-over-month growth in qualified leads. `LVR = (qualified leads this month - last month) / last month`.
- **Question it answers:** Is the lead engine accelerating or stalling?
- **Chart:** [Bar](type-bar.md), vertical, one bar per month, `sort: "none"`; negative months drop below zero.
- **Also works:** [Line](type-line.md) of the qualified-lead count itself.
- **Don't:** plot cumulative leads; a running total always rises and hides the down month.
- **KPI tile:** pct · up · prior period.
- **Spec:** [lead-velocity.json](../assets/metrics/lead-velocity.json) · [rendered](../assets/metrics/lead-velocity.html)

---

## Operations

### Net revenue retention (NRR)

- **Definition:** Revenue kept and grown from customers you had a year ago. `NRR = (starting ARR + expansion - contraction - churn) / starting ARR`.
- **Question it answers:** Do existing customers grow on their own, and in which segment do they shrink?
- **Chart:** [Bullet](type-bullet.md) by segment from zero, target tick at the goal (here 110%), bands for shrinking / 100-110% / 110%+.
- **Also works:** [Bar](type-bar.md) of NRR by quarter, zero-based.
- **Don't:** plot NRR on a 95-115% axis (a two-point dip looks like a collapse), or average segment NRRs without weighting by their starting ARR.
- **KPI tile:** pct · up · target.
- **Spec:** [nrr.json](../assets/metrics/nrr.json) · [rendered](../assets/metrics/nrr.html)

### Gross revenue retention (GRR)

- **Definition:** Revenue kept from last year's customers, counting losses only. `GRR = (starting ARR - contraction - churn) / starting ARR`, capped at 100%.
- **Question it answers:** How much revenue are we losing from existing customers?
- **Chart:** [Bar](type-bar.md), vertical, one bar per month, `sort: "none"`: churn plus contraction each month as a share of starting ARR. A GRR line near 90% looks flat from zero; the losses behind it don't. The bars sum to 100% - GRR, so say that in the subtitle.
- **Also works:** [Bullet](type-bullet.md) of GRR by segment against the target, when the question is which segment is short.
- **Don't:** draw GRR as a line on an 85-95% axis (a three-point slip becomes a cliff), or as a line on a zero axis where it flattens into nothing. Chart the losses instead. Don't let expansion into the formula (that is NRR).
- **KPI tile:** pct · up · last year.
- **Spec:** [grr.json](../assets/metrics/grr.json) · [rendered](../assets/metrics/grr.html)

### Logo churn

- **Definition:** Customers lost in a period as a share of customers at its start. `logo churn = customers lost / customers at start`.
- **Question it answers:** Are we losing more customers, and when did it change?
- **Chart:** [Bar](type-bar.md), vertical, one bar per month, `sort: "none"`, the spike focal.
- **Also works:** [Line](type-line.md) of the monthly rate.
- **Don't:** chart churned-customer counts while the base grows (the count rises even when the rate holds), or turn a monthly rate into an annual one by multiplying by 12 (compound it).
- **KPI tile:** `{"kind": "pct", "precision": 1}` · down · prior period.
- **Spec:** [logo-churn.json](../assets/metrics/logo-churn.json) · [rendered](../assets/metrics/logo-churn.html)

### Cohort retention

- **Definition:** Share of each signup cohort still active N months later. `retained at month N = active from cohort / cohort size`.
- **Question it answers:** Are newer customers staying longer than older ones?
- **Chart:** [Heatmap](type-heatmap.md), cohorts as rows, months since signup as columns, `domain: [0, 1]`, values printed. Months that haven't happened yet stay as empty cells, never zero.
- **Also works:** [Multi-line](type-multi-line.md) of retention curves, but the line types need dates on x, so months-since-signup curves need the heatmap today.
- **Don't:** stretch the color ramp over 78-98%; it paints a four-point gap as dark vs light. Don't fill future cells with zeros.
- **KPI tile:** pct (month-12 retention, latest mature cohort) · up · prior cohort.
- **Spec:** [cohort-retention.json](../assets/metrics/cohort-retention.json) · [rendered](../assets/metrics/cohort-retention.html)

### ARR bridge

- **Definition:** The movements that take ARR from the start of a period to the end. `ending ARR = starting ARR + new + expansion - contraction - churn`.
- **Question it answers:** What added ARR and what took it away?
- **Chart:** There is no waterfall type. Use a [Bar](type-bar.md) of the signed movements only (new and expansion positive, contraction and churn negative), `sort: "none"`, and put starting ARR, ending ARR and the net change in the subtitle or in KPI tiles.
- **Also works:** [Stacked bar](type-stacked-bar.md) of the gains (new + expansion) per quarter next to a second chart of the losses.
- **Don't:** add starting and ending ARR as bars on the same axis. A $33M bar next to a $1.2M movement flattens every movement into a sliver.
- **KPI tile:** currency (ending ARR) · up · prior period, with net new ARR as the change.
- **Spec:** [arr-bridge.json](../assets/metrics/arr-bridge.json) · [rendered](../assets/metrics/arr-bridge.html)

### Ticket volume and backlog

- **Definition:** Tickets created and resolved per period, and tickets still open at its end. `backlog(t) = backlog(t-1) + created - resolved`.
- **Question it answers:** Is support keeping up, and since when has it not?
- **Chart:** [Multi-line](type-multi-line.md) with created, resolved and open backlog on one ticket scale, backlog focal.
- **Also works:** [Area](type-area.md) of the backlog alone.
- **Don't:** chart created tickets alone (volume without resolutions says nothing about the backlog), or put backlog on a second axis.
- **KPI tile:** int (open backlog) · down · prior period.
- **Spec:** [ticket-volume-backlog.json](../assets/metrics/ticket-volume-backlog.json) · [rendered](../assets/metrics/ticket-volume-backlog.html)

### First response time

- **Definition:** Business hours from ticket creation to the first agent reply. Report the median and the share over target.
- **Question it answers:** How many customers wait too long for a first answer?
- **Chart:** [Histogram](type-histogram.md) with `threshold` at the target, highlighting the tickets above it; the label prints the share over.
- **Also works:** [Box plot](type-box-plot.md) by channel or priority.
- **Don't:** report the average; a few tickets left over a weekend drag it up while most customers get fast replies. Don't count calendar hours when the target is in business hours.
- **KPI tile:** pct (share within target) · up · target.
- **Spec:** [first-response-time.json](../assets/metrics/first-response-time.json) · [rendered](../assets/metrics/first-response-time.html)

### Resolution time vs SLA

- **Definition:** Share of tickets resolved within the SLA for their priority. `within SLA / tickets resolved`, per priority.
- **Question it answers:** Which priority is missing its SLA?
- **Chart:** [Bullet](type-bullet.md), one row per priority, each SLA in the `unit` line, target tick at the goal.
- **Also works:** [Bar](type-bar.md) of within-SLA % by priority.
- **Don't:** plot raw resolution hours for all priorities on one axis (a 4-hour SLA and a 7-day SLA can't share a scale), or blend priorities into one rate.
- **KPI tile:** pct · up · target.
- **Spec:** [resolution-time-vs-sla.json](../assets/metrics/resolution-time-vs-sla.json) · [rendered](../assets/metrics/resolution-time-vs-sla.html)

### CSAT / NPS

- **Definition:** NPS is the share of promoters (9-10) minus the share of detractors (0-6). CSAT is the share of satisfied responses (4-5 of 5).
- **Question it answers:** How do customers feel, and is a low score driven by unhappy customers or lukewarm ones?
- **Chart:** [Percent stacked bar](type-percent-stacked-bar.md) of detractors, passives and promoters by segment, detractors focal on the baseline, NPS in each label.
- **Also works:** [Bar](type-bar.md) of NPS by segment, zero-based (NPS can be negative).
- **Don't:** average the 0-10 scores (NPS is not a mean), or chart NPS without n; 20 responses swing it by 10 points.
- **KPI tile:** int (NPS) or pct (CSAT) · up · prior period.
- **Spec:** [csat-nps.json](../assets/metrics/csat-nps.json) · [rendered](../assets/metrics/csat-nps.html)

### Time to value

- **Definition:** Days from contract signature to the customer's first meaningful use. Report the median per signing cohort.
- **Question it answers:** Are new customers getting live faster?
- **Chart:** [Ridgeline](type-ridgeline.md), one ridge per signing quarter in time order, medians marked. Shows the shift and whether the slow tail shrank too.
- **Also works:** [Box plot](type-box-plot.md) by cohort.
- **Don't:** average days (a few stalled projects dominate), or leave out customers who haven't reached value yet without saying so.
- **KPI tile:** int (median days) · down · prior cohort.
- **Spec:** [time-to-value.json](../assets/metrics/time-to-value.json) · [rendered](../assets/metrics/time-to-value.html)

### Implementation timeline

- **Definition:** Planned and actual dates for each task in a customer rollout, with dependencies.
- **Question it answers:** Is go-live on track, and which task moved it?
- **Chart:** [Gantt](type-gantt.md) with phases as groups, dependencies, a `today` line, and the late task focal.
- **Also works:** [Dot plot](type-dot-plot.md) of planned vs actual end date per task.
- **Don't:** show the plan without today's date or without dependencies; the reader can't tell what a slip pushes.
- **KPI tile:** int (days late vs plan) · down · target (planned go-live).
- **Spec:** [implementation-timeline.json](../assets/metrics/implementation-timeline.json) · [rendered](../assets/metrics/implementation-timeline.html)

### Team capacity / utilization

- **Definition:** Assigned or billable hours as a share of available hours. `utilization = assigned hours / available hours`.
- **Question it answers:** Which team is overloaded, and for how long?
- **Chart:** [Heatmap](type-heatmap.md), teams as rows, months as columns, `domain: [0, 1.2]`, values printed, the overloaded team focal. State the target in the subtitle.
- **Also works:** [Bullet](type-bullet.md) of the latest month per team against the target.
- **Don't:** average utilization across teams (one team at 111% and one at 68% average to "fine"), or color a fixed 80% target as the "good" midpoint when under-target isn't bad.
- **KPI tile:** pct · near target · target.
- **Spec:** [team-utilization.json](../assets/metrics/team-utilization.json) · [rendered](../assets/metrics/team-utilization.html)

### DSO / AR aging

- **Definition:** DSO is the average days to collect: `DSO = accounts receivable / revenue in period x days in period`. AR aging buckets receivables by days past due.
- **Question it answers:** Is cash collection slowing, and how much is seriously overdue?
- **Chart:** [Stacked bar](type-stacked-bar.md), vertical, one bar per month, the 90+ days bucket focal on the baseline and everything younger as one muted part. DSO goes in the subtitle or a KPI tile.
- **Also works:** [Heatmap](type-heatmap.md) of aging bucket by month when every bucket matters.
- **Don't:** stack five aging buckets in five colors; nothing stands out and the focal bucket floats. Don't chart DSO from a single month's revenue in a seasonal business.
- **KPI tile:** int (DSO, days) · down · prior period.
- **Spec:** [dso-ar-aging.json](../assets/metrics/dso-ar-aging.json) · [rendered](../assets/metrics/dso-ar-aging.html)
