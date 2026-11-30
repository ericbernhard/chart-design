#!/usr/bin/env python3
"""Extract the chart <svg> from a rendered HTML file as a standalone .svg.

  python3 scripts/export_svg.py chart.html [out.svg] [--system-fonts]

The standalone file opens in browsers, Figma, Illustrator and Keynote. Web-font
families are kept; unless --system-fonts is given, a <style> @import of the
Google Fonts stylesheet is embedded so browsers render the same faces.
No browser or Playwright required.
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def extract(html: str, system_fonts: bool = False) -> str:
    charts = [s for s in re.findall(r"<svg\b.*?</svg>", html, re.S) if "data-chart-type" in s]
    if not charts:
        raise SystemExit("export_svg.py: no chart <svg> in this file")
    if len(charts) > 1:
        raise SystemExit("export_svg.py: several charts in this file (a gallery?); export a single chart file")
    svg = charts[0]
    svg = re.sub(r'\sstyle="min-width:\d+px"', "", svg, count=1)
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
    if vb:
        svg = svg.replace("<svg ", f'<svg width="{vb.group(1)}" height="{vb.group(2)}" ', 1)
    link = re.search(r'<link href="(https://fonts\.googleapis\.com/css2\?[^"]+)"', html)
    if link and not system_fonts:  # the same fonts the rendered page loaded (&amp; already escaped in HTML)
        style = f'<style>@import url("{link.group(1).replace("&amp;", "&").replace("&", "&amp;")}");</style>'
        svg = re.sub(r"(</desc>)", r"\1" + style, svg, count=1)
    ET.fromstring(svg)  # must stay well-formed
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + svg + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--system-fonts", action="store_true")
    a = ap.parse_args(argv)
    src = Path(a.src)
    out = Path(a.out) if a.out else src.with_suffix(".svg")
    out.write_text(extract(src.read_text(encoding="utf-8"), a.system_fonts), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
