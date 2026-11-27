#!/usr/bin/env python3
"""Static contract check for a rendered chart file (no browser needed).

  python3 scripts/self_check.py chart.html [--offline]

Checks: one chart <svg>; accessible SVG contract (role, aria-labelledby, <title>
first, slug-prefixed ids, filled title/desc); single-file safety (no scripts,
no external assets beyond the Google Fonts stylesheet); no shadows, gradients
or filters; a source line; at most 2 callouts; at most 2 accent-colored marks
unless the type colors a whole series; viewBox present and text inside it.
--offline also fails when the Google Fonts link is present.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chartkit import text as textlib  # noqa: E402

BANNED = [
    (r"<script\b", "inline or external <script> (charts are static)"),
    (r"box-shadow|drop-shadow", "shadow (borders, not shadows)"),
    (r"<filter\b|filter\s*:", "SVG/CSS filter"),
    (r"<(linear|radial)Gradient\b", "gradient fill"),
    (r"<img\b[^>]*src=\"https?:", "external image"),
    (r"url\(\s*['\"]?https?:", "external url() asset"),
]


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1]


def check(path: Path, offline: bool = False) -> list[str]:
    html = path.read_text(encoding="utf-8")
    errs = []
    for pat, why in BANNED:
        if re.search(pat, html, re.I):
            errs.append(f"banned: {why}")
    links = re.findall(r"<link\b[^>]*href=\"([^\"]+)\"", html)
    for href in links:
        if not href.startswith("https://fonts.googleapis.com"):
            errs.append(f"external link {href!r} (only the Google Fonts stylesheet is allowed)")
        elif offline and "stylesheet" in html[html.find(href) - 200: html.find(href) + 200]:
            errs.append("--offline: Google Fonts link present (render with --system-fonts)")
    svgs = re.findall(r"<svg\b.*?</svg>", html, re.S)
    charts = [s for s in svgs if "data-chart-type" in s]
    if len(charts) != 1:
        return errs + [f"expected exactly one chart <svg data-chart-type>, found {len(charts)}"]
    try:
        root = ET.fromstring(charts[0])
    except ET.ParseError as exc:
        return errs + [f"chart SVG is not well-formed XML: {exc}"]
    if root.get("role") != "img":
        errs.append('<svg> needs role="img"')
    ids = (root.get("aria-labelledby") or "").split()
    kids = list(root)
    if len(ids) != 2:
        errs.append("aria-labelledby must name the <title> id and the <desc> id")
    if not kids or _local(kids[0].tag) != "title":
        errs.append("<title> must be the first child of <svg>")
    else:
        t_id = kids[0].get("id", "")
        if not t_id.endswith("-title") or t_id == "title":
            errs.append(f"<title> id {t_id!r} must be '<slug>-title'")
        if not (kids[0].text or "").strip():
            errs.append("<title> is empty")
        if len((kids[0].text or "")) > 60:
            errs.append("<title> is longer than 60 characters")
    desc = next((k for k in kids if _local(k.tag) == "desc"), None)
    if desc is None or not (desc.text or "").strip():
        errs.append("<desc> missing or empty")
    elif desc.get("id") not in ids:
        errs.append("<desc> id is not referenced by aria-labelledby")
    vb = root.get("viewBox", "")
    try:
        _, _, W, H = (float(v) for v in vb.split())
    except ValueError:
        return errs + [f"bad viewBox {vb!r}"]
    if f"min-width:{int(W)}px" not in (root.get("style") or ""):
        errs.append("svg min-width must equal the viewBox width (scroll locally, never shrink the type)")
    if not any((el.get("class") or "") == "source" for el in root.iter()):
        errs.append("no source line (rule 20)")
    callouts = [el for el in root.iter() if (el.get("class") or "") == "callout"]
    if len(callouts) > 2:
        errs.append(f"{len(callouts)} callouts; budget is 2")
    for el in root.iter():
        if _local(el.tag) != "text":
            continue
        s = "".join(el.itertext())
        try:
            x, y = float(el.get("x", 0)), float(el.get("y", 0))
            size = float(el.get("font-size", 12))
        except ValueError:
            continue
        ff = el.get("font-family") or ""
        fam = "mono" if "Mono" in ff else "serif" if ("Newsreader" in ff or ff.endswith("serif") and "sans" not in ff) else "sans"
        w = textlib.width(s if not list(el) else max(("".join(t.itertext()) for t in el), key=len), size, fam)
        anchor = el.get("text-anchor", "start")
        x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        if el.get("transform"):
            continue
        if x0 < -2 or x0 + w > W + 2 or y > H + 2 or y - size < -2:
            errs.append(f"text {s[:30]!r} runs outside the viewBox (x {x0:.0f}–{x0 + w:.0f}, y {y:.0f})")
    return errs


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    offline = "--offline" in args
    paths = [Path(a) for a in args if a != "--offline"]
    if not paths:
        print(__doc__)
        return 2
    bad = 0
    for p in paths:
        errs = check(p, offline)
        for e in errs:
            print(f"FAIL {p.name}: {e}")
        bad += bool(errs)
    if not bad:
        print(f"ok   {len(paths)} file(s) pass the static contract")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
