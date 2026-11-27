"""Gantt chart: tasks as bars positioned on a calendar, with optional groups, dependencies and a today line."""
from __future__ import annotations

from .. import axes, svg
from .. import text as textlib
from ..ctx import FONT_LABEL, SpecError
from ..scales import Time, parse_date

META = {
    "slug": "gantt",
    "name": "Gantt chart",
    "family": "process",
    "encoding": "position on a time axis",
    "best_for": "A schedule: when each task starts and ends, what depends on what, and where today falls",
    "read": "Each row is a task; its bar runs from start date to end date on the calendar below, so bar length is duration. Thin arrows join a task to the one waiting on it. The dashed line is today.",
    "why": "Position on a shared time axis lets the eye read sequence, overlap and slack at once. Muting routine tasks and accenting the one that drives the date shows where the schedule risk sits.",
    "watch": "A Gantt shows the plan, not effort or progress: a long bar is not a big task. Past ~25 rows split by phase. Dependency arrows get tangled fast; show only the ones that matter.",
}


def _day(slug, v, field, task):
    try:
        return parse_date(v)
    except (TypeError, ValueError) as exc:
        raise SpecError(f"{slug}: task {task!r} has {field} = {v!r}, not a date (use YYYY-MM-DD)") from exc


def _dur(days: int) -> str:
    if days < 14:
        return f"{days} d"
    if days < 70:
        return f"{round(days / 7)} wk"
    return f"{round(days / 30.4)} mo"


def render(ctx) -> None:
    slug = "gantt"
    if not isinstance(ctx.data, list) or not ctx.data:
        raise SpecError("gantt: `data` must be a non-empty list of task rows")
    tcol, scol, ecol = ctx.field("task"), ctx.field("start"), ctx.field("end")
    gcol = ctx.field("group", required=False)
    dcol = ctx.field("depends", required=False)
    tasks = []
    names = set()
    for i, row in enumerate(ctx.data):
        name = row.get(tcol)
        if name in (None, ""):
            raise SpecError(f"gantt: row {i} has no `{tcol}` (encoding.task)")
        name = str(name)
        if name in names:
            raise SpecError(f"gantt: task {name!r} appears twice; task names must be unique")
        names.add(name)
        s, e = _day(slug, row.get(scol), "start", name), _day(slug, row.get(ecol), "end", name)
        if e < s:
            raise SpecError(f"gantt: task {name!r} ends ({row.get(ecol)}) before it starts ({row.get(scol)})")
        deps = row.get(dcol) if dcol else None
        deps = [] if deps in (None, "") else ([str(d) for d in deps] if isinstance(deps, list) else [str(deps)])
        tasks.append({"name": name, "s": s, "e": e, "raw": (row.get(scol), row.get(ecol)),
                      "group": str(row.get(gcol)) if gcol and row.get(gcol) not in (None, "") else None,
                      "deps": deps})
    for t in tasks:
        for d in t["deps"]:
            if d not in names:
                raise SpecError(f"gantt: task {t['name']!r} depends on {d!r}, which is not a task")
    for f in ctx.focus:
        if f not in names:
            raise SpecError(f"gantt: focus {f!r} is not a task")

    # rows: group heading rows, then that group's tasks, in data order
    rows, seen = [], []
    for t in tasks:
        g = t["group"]
        if g is not None and g not in seen:
            seen.append(g)
    if seen:
        for g in seen:
            rows.append(("head", g))
            rows.extend(("task", t) for t in tasks if t["group"] == g)
        rows.extend(("task", t) for t in tasks if t["group"] is None)
    else:
        rows = [("task", t) for t in tasks]

    today = ctx.opt.get("today")
    today_d = _day(slug, today, "options.today", "(chart)") if today else None
    dom = [t["s"] for t in tasks] + [t["e"] for t in tasks] + ([today_d] if today_d else [])
    label_w = max(textlib.width(t["name"], FONT_LABEL, "sans", 600) for t in tasks)
    label_w = max(label_w, max((textlib.width(g.upper(), 10, "mono") * 1.1 for g in seen), default=0))
    plot = ctx.plot_rect(left=24 + label_w + 16, right=56, top=34 if today_d else 20, bottom=32)
    x = Time(dom, [plot.x, plot.x1], count=ctx.opt.get("ticks", 6))
    pitch = min(30.0, plot.h / len(rows))
    plot.h = pitch * len(rows)
    bar_h = pitch * 0.6

    axes.x_time(ctx, x, plot, grid=True)
    by_group = {g: i for i, g in enumerate(seen)}
    use_group_color = bool(ctx.opt.get("color_by_group")) and seen and not ctx.focus
    if use_group_color and len(seen) > 6:
        raise SpecError("gantt: color_by_group supports up to 6 groups; use focus instead")
    cy_of, ends = {}, {}
    for r, (kind, item) in enumerate(rows):
        top = plot.y + r * pitch
        cy = top + pitch / 2
        if kind == "head":
            ctx.add(ctx.label(24, cy + 4, item.upper(), size=10, role="soft", weight=500, family="mono",
                              letter_spacing="0.12em"))
            ctx.add(svg.el("line", x1=float(plot.x), x2=float(plot.x1), y1=float(top + 1), y2=float(top + 1),
                           stroke=ctx.c("rule"), stroke_width=1))
            continue
        t = item
        focal = ctx.is_focus(t["name"])
        if use_group_color:
            fill = ctx.series(by_group[t["group"]])
        else:
            fill = ctx.mark(t["name"])
        x0, x1 = x(t["s"]), x(t["e"])
        if x1 - x0 < 3:  # same-day task: draw a milestone diamond
            d = bar_h / 2
            ctx.add(svg.el("path", svg.title(f"{t['name']}: {t['raw'][0]}"),
                           d=f"M{x0:.2f},{cy - d:.2f} L{x0 + d:.2f},{cy:.2f} L{x0:.2f},{cy + d:.2f} L{x0 - d:.2f},{cy:.2f} Z",
                           fill=fill, class_="milestone"))
            x1 = x0 + d
            day = t["s"]
            ctx.add_overlay(ctx.mono(x1 + 6, cy + 4, f"{day:%b} {day.day}", size=10,
                                     role="accent" if focal else "soft"))
        else:
            days = (t["e"] - t["s"]).days
            ctx.add(svg.el("rect", svg.title(f"{t['name']}: {t['raw'][0]} → {t['raw'][1]} ({days} days)"),
                           x=float(x0), y=float(cy - bar_h / 2), width=float(x1 - x0), height=float(bar_h),
                           fill=fill, data_v=f"{days}", class_="task"))
            ctx.add_overlay(ctx.mono(x1 + 6, cy + 4, _dur(days), size=10, role="accent" if focal else "soft"))
        ctx.add(ctx.label(24 + label_w, cy + 4, t["name"], size=FONT_LABEL, role="accent" if focal else "ink",
                          anchor="end"))
        cy_of[t["name"]] = cy
        ends[t["name"]] = (x0, x1)
        ctx.anchor(t["name"], x1 + 4, cy)
        ctx.anchor(f"{t['name']}:start", x0, cy)

    for t in tasks:
        for d in t["deps"]:
            _arrow(ctx, ends[d][1], cy_of[d], ends[t["name"]][0], cy_of[t["name"]], bar_h)

    if today_d:
        tx = x(today_d)
        ctx.add(svg.el("line", x1=float(tx), x2=float(tx), y1=float(plot.y - 10), y2=float(plot.y1),
                       stroke=ctx.c("link"), stroke_width=1.25, stroke_dasharray="4,3", class_="today"))
        ctx.add(ctx.mono(tx, plot.y - 16, f"Today · {today}", size=10, role="link", anchor="middle", weight=500))
        ctx.anchor("today", tx, plot.y)


def _arrow(ctx, xa, ya, xb, yb, bar_h) -> None:
    """Finish-to-start link: out of the predecessor's end, down, into the successor's start."""
    col = ctx.c("soft")
    down = 1 if yb > ya else -1
    y_from = ya + down * bar_h / 2
    if xb - xa >= 8:
        pts = [(xa + 4, y_from), (xa + 4, yb), (xb - 5, yb)]
        tip = (xb, yb)
        head = f"M{tip[0]:.2f},{tip[1]:.2f} L{tip[0] - 5:.2f},{tip[1] - 3:.2f} L{tip[0] - 5:.2f},{tip[1] + 3:.2f} Z"
    else:
        # successor starts before/at the predecessor's end: drop to its bar top-left
        pts = [(xa - 2, y_from), (xa - 2, yb - down * (bar_h / 2 + 5))]
        tip = (xa - 2, yb - down * bar_h / 2)
        head = (f"M{tip[0]:.2f},{tip[1]:.2f} L{tip[0] - 3:.2f},{tip[1] - down * 5:.2f} "
                f"L{tip[0] + 3:.2f},{tip[1] - down * 5:.2f} Z")
    ctx.add(svg.el("path", d=svg.path_d(pts), fill="none", stroke=col, stroke_width=1, class_="dependency"))
    ctx.add(svg.el("path", d=head, fill=col))
