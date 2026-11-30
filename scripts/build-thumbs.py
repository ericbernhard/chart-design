#!/usr/bin/env python3
"""Rasterize every example (light + dark) to gallery/README thumbnails.

  python3 scripts/build-thumbs.py [slug ...]

Writes skills/chart-design/assets/thumbs/<slug>.png and <slug>-dark.png at
640px wide for each chart type, dashboard-<slug>{,-dark}.png for each dashboard
(the top of the page) and metric-<slug>.png for each metric playbook chart.
Arguments filter by slug (a dashboard or metric slug works too).
Needs Playwright (Chromium); Pillow optional for downscaling.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills" / "chart-design" / "assets"
THUMB_W = 640


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright

    only = set(sys.argv[1:] if argv is None else argv)
    out_dir = ASSETS / "thumbs"
    out_dir.mkdir(exist_ok=True)
    specs = sorted(p.stem for p in (ASSETS / "specs").glob("*.json"))
    try:
        from PIL import Image
    except ImportError:
        Image = None
    jobs = []  # (slug, source html, output png, selector)
    for slug in specs:
        for suffix in ("", "-dark"):
            jobs.append((slug, ASSETS / f"example-{slug}{suffix}.html", out_dir / f"{slug}{suffix}.png", "svg[data-chart-type]"))
    for spec in sorted((ASSETS / "dashboards").glob("*.json")):
        for suffix in ("", "-dark"):
            jobs.append((spec.stem, ASSETS / f"dashboard-{spec.stem}{suffix}.html",
                         out_dir / f"dashboard-{spec.stem}{suffix}.png", "main.dash"))
    for spec in sorted((ASSETS / "metrics").glob("*.json")):
        jobs.append((spec.stem, ASSETS / "metrics" / f"{spec.stem}.html", out_dir / f"metric-{spec.stem}.png",
                     "svg[data-chart-type]"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(device_scale_factor=1, viewport={"width": 1400, "height": 1200})
        for slug, src, out, sel in jobs:
            if only and slug not in only:
                continue
            page.goto(src.resolve().as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            if sel == "main.dash":  # a dashboard thumbnail is its top: title, KPI row and first panels
                box = page.locator(sel).bounding_box()
                page.screenshot(path=str(out), clip={"x": box["x"], "y": box["y"], "width": box["width"],
                                                     "height": min(box["height"], box["width"] * 0.5625)})
            else:
                page.locator(sel).first.screenshot(path=str(out))
            if Image:
                im = Image.open(out)
                h = round(im.height * THUMB_W / im.width)
                small = im.convert("RGB").resize((THUMB_W, h), Image.LANCZOS)
                # 256-color adaptive palette: flat chart colors survive, files shrink ~3x
                small.quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
            print(f"wrote {out.relative_to(ROOT)}")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
