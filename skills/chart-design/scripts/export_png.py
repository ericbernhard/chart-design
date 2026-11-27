#!/usr/bin/env python3
"""Rasterize a chart HTML file to PNG with Playwright (Chromium).

  python3 scripts/export_png.py chart.html chart.png [scale] [--full-page]

Default captures the <svg> only at device scale 2. `--full-page` captures the
whole page (title, dek, notes). Requires: pip install playwright && playwright install chromium
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

INSTALL_HINT = "PNG export needs Playwright: pip install playwright && python3 -m playwright install chromium"


def export(src: Path, out: Path, scale: float = 2.0, full_page: bool = False) -> Path:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(INSTALL_HINT) from exc
    html = src.read_text(encoding="utf-8")
    if "<svg" not in html:
        raise SystemExit(f"{src}: no <svg> element to export")
    if html.count("<svg") > 1 and not full_page and 'data-chart-type' in html and html.count("data-chart-type") > 1:
        raise SystemExit(f"{src}: holds several charts (a gallery?); export one chart file")
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(device_scale_factor=scale, viewport={"width": 1400, "height": 900})
        page.goto(src.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts && document.fonts.ready")
        if full_page:
            page.screenshot(path=str(out), full_page=True)
        else:
            page.locator("svg[data-chart-type]").first.screenshot(path=str(out))
        browser.close()
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out", nargs="?")
    ap.add_argument("scale", nargs="?", type=float, default=2.0)
    ap.add_argument("--full-page", action="store_true")
    a = ap.parse_args(argv)
    if not (1 <= a.scale <= 4) or not math.isfinite(a.scale):
        ap.error("scale must be a number from 1 to 4")
    src = Path(a.src)
    out = Path(a.out) if a.out else src.with_suffix(".png")
    export(src, out, a.scale, a.full_page)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
