# Export — SVG and PNG

Export is manual: produce files only when asked ("export", "save as PNG", "give me the SVG"). The render-and-look preview is not an export and stays in a scratch folder.

## SVG

```bash
python3 scripts/export_svg.py chart.html [out.svg] [--system-fonts]
```

- Extracts the one chart `<svg>`, adds explicit `width`/`height` from the viewBox, drops the page-only `min-width` style.
- Embeds `@import` of the Google Fonts stylesheet so browsers render the same faces. In Figma, Illustrator or Keynote the families resolve only if installed; pass `--system-fonts` for platform faces.
- Keeps `<title>`, `<desc>`, role and aria attributes, and every mark's native `<title>` tooltip.
- No browser needed.

## PNG

```bash
python3 scripts/export_png.py chart.html [out.png] [scale] [--full-page]
```

- Captures the chart `<svg>` at device scale 2 by default (1–4, fractional allowed). `--full-page` captures the title, dek and (full variant) note cards too.
- Needs Playwright: `pip install playwright && python3 -m playwright install chromium`. If it is missing, print that line and stop; never auto-install.
- Waits for fonts before capture, so the PNG matches the browser.

## Sizing for a destination

Pick the frame at render time with `size`, not at export time:

| Destination | `size` | PNG at scale 2 |
|---|---|---|
| Doc / wiki / README | `doc-inline` (960×540) | 1920×1080 |
| Wide doc | `doc-wide` (1200×600) | 2400×1200 |
| Slide | `slide-16x9` (1280×720) | 2560×1440 |
| Link preview card | `social-og` (1200×630) | 2400×1260 |
| Square post | `social-square` (1080×1080) | 2160×2160 |

## Edge cases

- **The gallery (`assets/index.html`) holds many charts:** refuse and ask which chart file.
- **No chart `<svg>` in the file:** refuse; write nothing.
- **Several of `--svg-only`/`--png-only` (command flags):** mutually exclusive; reject.

Report each output path and size when done.
