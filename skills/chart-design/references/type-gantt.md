# Gantt chart

**Best for:** a schedule: when each task starts and ends, what waits on what, and where today falls in the plan.

**Decision-tree route:** Not on the data-to-viz tree (it is a process chart): TIME SERIES → intervals per item → bars on a time axis.
**Encoding:** position of both bar ends on a shared time axis (Cleveland rank 1); bar length is duration.
**Example:** [`assets/example-gantt.html`](../assets/example-gantt.html) · [dark](../assets/example-gantt-dark.html) · [full](../assets/example-gantt-full.html)

## Spec

```json
{
  "type": "gantt",
  "title": "Go-live moved to January 19 because the HRIS integration started two weeks late",
  "source": "Illustrative data",
  "data": [{"phase": "Kickoff", "task": "Kickoff call", "start": "2026-10-05", "end": "2026-10-05", "after": null},
           {"phase": "Kickoff", "task": "Success plan signed off", "start": "2026-10-06", "end": "2026-10-16", "after": "Kickoff call"}],
  "encoding": {"task": "task", "start": "start", "end": "end", "group": "phase", "depends": "after"},
  "focus": ["HRIS integration"],
  "options": {"today": "2026-11-30"}
}
```

| Channel | Column type | Meaning |
|---|---|---|
| `task` | text, unique | One row per task, in data order |
| `start` | date (`YYYY-MM-DD`) | Bar start |
| `end` | date | Bar end; equal to start draws a milestone diamond with its date |
| `group` | categoric (optional) | Phase heading rows; tasks grouped under them in first-seen order |
| `depends` | task name or list (optional) | Finish-to-start arrows from each named task into this one |

| Option | Default | Effect |
|---|---|---|
| `today` | — | Date for a dashed `link` line labelled "Today"; the axis extends to include it |
| `color_by_group` | `false` | Color bars by group with the series palette (≤6 groups, only without `focus`) |
| `ticks` | `6` | Approximate number of time-axis labels |

**Anchors:** each task name (just past its bar end), `<task>:start`, and `today`.

## Layout conventions

- Task names right-aligned in a label column; group headings in mono uppercase `soft` with a `rule` line above.
- Bars `muted`, the focal task `accent`; duration printed after each bar (d / wk / mo) in mono.
- Monthly (or daily, for short plans) vertical gridlines in `rule`; the axis at the bottom.
- Dependency arrows in `soft` 1px: out of the predecessor's end, down, into the successor's start.
- Validation: end before start, duplicate task names and unknown dependencies are rejected.

## Anti-patterns

- Reading bar length as effort or importance; it is calendar time only.
- Every dependency drawn on a large plan: show only the ones on the critical path.
- Color for every phase plus an accent: pick one.
- More than ~25 rows on one chart: split by phase.

## Switch to

- Progress against a target per workstream → [bullet](type-bullet.md).
- Flow volumes between stages → [funnel](type-funnel.md) or [sankey](type-sankey.md).
