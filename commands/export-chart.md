---
description: Export a chart-design HTML file to .svg and/or .png next to the source
argument-hint: <html-file> [--svg-only|--png-only] [--scale=N] [--full-page] [--system-fonts] [--output=<path>]
allowed-tools:
  - Read
  - Bash
  - Glob
---

Export the chart HTML at `$1` following [`skills/chart-design/references/export.md`](../skills/chart-design/references/export.md). That reference is the source of truth; run the packaged `skills/chart-design/scripts/export_svg.py` and `skills/chart-design/scripts/export_png.py` rather than reimplementing them.

Full argument string: `$ARGUMENTS`

## Defaults

- No format flag → both `.svg` and `.png` beside the source (`chart.html` → `chart.svg`, `chart.png`).
- PNG at device scale 2; `--scale` accepts 1–4, fractional allowed.

## Required behaviour

1. No path given → ask which `.html` file. Don't guess.
2. Source is the gallery (`assets/index.html`) or holds several charts → refuse and ask for one chart file.
3. Source has no chart `<svg>` → refuse; write nothing.
4. PNG requested and Playwright missing → print the install line from the reference and stop. Never auto-install.
5. `--svg-only` and `--png-only` together → reject as mutually exclusive.
6. `--scale` non-numeric or outside 1–4 → reject.

Report each output path and its size.
