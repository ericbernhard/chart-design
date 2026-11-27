# Contributing

Thanks for helping. Chart Design is small on purpose: one renderer, one style guide, one module per chart type.

## Setup

```bash
git clone https://github.com/ericbernhard/chart-design.git && cd chart-design
python3 skills/chart-design/scripts/doctor.py
pip install playwright && python3 -m playwright install chromium   # for thumbnails, PNG export and render lint
```

## Adding or changing a chart type

1. `skills/chart-design/scripts/chartkit/types/<slug>.py` with `META` (slug, name, family, encoding, best_for, read, why, watch) and `render(ctx)`. Colors only through `ctx.c(role)`, `ctx.series(i)`, `ctx.seq`, `ctx.div`; never hex literals. Tag encoded marks with `ctx.len_attrs`, `ctx.area_attrs` or `ctx.angle_attrs` so `verify_marks.py` can measure them.
2. `skills/chart-design/assets/specs/<slug>.json`: illustrative data labelled `"source": "Illustrative data"`, a takeaway title, ≤2 focus keys, ≤2 annotations.
3. `skills/chart-design/references/type-<slug>.md` with the sections every type reference has (Best for, Decision-tree route, Encoding, Spec, Layout conventions, Anti-patterns, Switch to), plus **When this chart is allowed** for types the principles discourage.
4. A row in the SKILL.md chart-type guide.
5. Rebuild and check:

```bash
python3 scripts/build-examples.py
python3 scripts/build-thumbs.py <slug>
python3 scripts/build-gallery.py && python3 scripts/build-readme.py
python3 -m unittest discover -s scripts/tests
python3 skills/chart-design/scripts/self_check.py skills/chart-design/assets/example-*.html
python3 skills/chart-design/scripts/verify_marks.py skills/chart-design/assets/example-*.html
python3 scripts/lint-render.py
```

Open the light and dark examples and look at them before opening a pull request. Attach the two thumbnails to the PR.

## Ground rules

- Examples are generated from specs; CI fails a hand-edited example.
- A change never weakens the check that judges it. If a check is wrong, fix it in its own pull request and say why.
- Python standard library only in `skills/`. Playwright is optional and only for export and maintainer tooling.
- Changing a palette value means running `verify_palette.py`.
