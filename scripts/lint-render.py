#!/usr/bin/env python3
"""Render-time lint with real font metrics (Playwright/Chromium).

  python3 scripts/lint-render.py [file.html ...]   # default: every example, dashboard and metric page

For each chart (every panel on a dashboard), measures every <text> with the browser's layout and fails on:
  - text outside the SVG viewBox
  - two text elements overlapping (intersection > 12% of the smaller box)
Runs with the network blocked, so it measures the system-font fallback: the
worst case for width. A chart that passes here passes with web fonts too.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills" / "chart-design" / "assets"

JS = """
() => [...document.querySelectorAll('svg[data-chart-type]')].map(svg => {
  const vb = svg.viewBox.baseVal;
  const out = [];
  for (const t of svg.querySelectorAll('text')) {
    if (t.closest('title')) continue;
    const b = t.getBBox();
    if (b.width === 0 || b.height === 0) continue;
    // Glyph boxes carry ascender/descender slack; inset 15% of the height top and bottom.
    const pad = b.height * 0.15;
    const m = t.getCTM();              // text-local -> svg user space (includes rotate())
    const s = svg.getCTM();            // svg user space -> viewport; undo it
    const inv = s.inverse().multiply(m);
    const corners = [[b.x, b.y + pad], [b.x + b.width, b.y + pad],
                     [b.x + b.width, b.y + b.height - pad], [b.x, b.y + b.height - pad]]
      .map(([x, y]) => [inv.a * x + inv.c * y + inv.e, inv.b * x + inv.d * y + inv.f]);
    out.push({s: t.textContent.trim().slice(0, 40), poly: corners,
              rotated: Math.abs(inv.b) > 1e-6});
  }
  return {W: vb.width, H: vb.height, texts: out};
})
"""

# Dashboard KPI tiles are HTML: fail when a tile's text is wider than its tile (clipped or spilling).
TILES_JS = """
() => [...document.querySelectorAll('.kpi')].flatMap(t => {
  const box = t.getBoundingClientRect();
  return [...t.querySelectorAll('p')].filter(p => {
    const r = document.createRange(); r.selectNodeContents(p);
    const b = r.getBoundingClientRect();
    return b.right > box.right - 1 || b.left < box.left + 1;
  }).map(p => p.textContent.trim().slice(0, 40));
})
"""


def _project(poly, ax):
    vals = [p[0] * ax[0] + p[1] * ax[1] for p in poly]
    return min(vals), max(vals)


def overlaps(a, b) -> bool:
    """Separating-axis test on the (possibly rotated) inset glyph rectangles.

    Axis-aligned pairs must also share more than 12% of the smaller box, so
    hairline touches between neighbouring tick labels don't count.
    """
    pa, pb = a["poly"], b["poly"]
    for poly in (pa, pb):
        for i in range(4):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % 4]
            ax = (y0 - y1, x1 - x0)
            amin, amax = _project(pa, ax)
            bmin, bmax = _project(pb, ax)
            if amax <= bmin or bmax <= amin:
                return False
    if a["rotated"] or b["rotated"]:
        return True
    xa, ya = [p[0] for p in pa], [p[1] for p in pa]
    xb, yb = [p[0] for p in pb], [p[1] for p in pb]
    ix = min(max(xa), max(xb)) - max(min(xa), min(xb))
    iy = min(max(ya), max(yb)) - max(min(ya), min(yb))
    smaller = min((max(xa) - min(xa)) * (max(ya) - min(ya)), (max(xb) - min(xb)) * (max(yb) - min(yb)))
    return ix * iy > 0.12 * smaller


def lint(page, path: Path) -> list[str]:
    page.goto(path.resolve().as_uri(), wait_until="load")
    charts = page.evaluate(JS)
    errs = [f"KPI tile text {t!r} overflows its tile" for t in page.evaluate(TILES_JS)]
    if not charts and not page.query_selector(".kpi"):
        return ["no chart <svg data-chart-type> or KPI tile found"]
    for k, data in enumerate(charts, 1):
        pre = "" if len(charts) == 1 else f"panel {k}: "
        errs += [pre + e for e in _lint_chart(data)]
    return errs


def _lint_chart(data) -> list[str]:
    errs = []
    W, H, texts = data["W"], data["H"], data["texts"]
    for t in texts:
        xs, ys = [p[0] for p in t["poly"]], [p[1] for p in t["poly"]]
        if min(xs) < -1 or min(ys) < -1 or max(xs) > W + 1 or max(ys) > H + 1:
            errs.append(f"text {t['s']!r} leaves the viewBox ({min(xs):.0f},{min(ys):.0f})–({max(xs):.0f},{max(ys):.0f})")
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            if overlaps(texts[i], texts[j]):
                errs.append(f"text {texts[i]['s']!r} overlaps {texts[j]['s']!r}")
    return errs


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright

    args = sys.argv[1:] if argv is None else argv
    paths = [Path(a) for a in args] or sorted(
        [p for p in ASSETS.glob("example-*.html") if not p.stem.endswith("-full")]
        + list(ASSETS.glob("dashboard-*.html")) + list((ASSETS / "metrics").glob("*.html")))
    bad = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1500, "height": 1200})
        ctx.route("**/*", lambda route: route.abort() if route.request.url.startswith("http") else route.continue_())
        page = ctx.new_page()
        for path in paths:
            errs = lint(page, path)
            for e in errs:
                print(f"FAIL {path.name}: {e}")
            bad += bool(errs)
        browser.close()
    print(f"{len(paths)} file(s), {bad} with problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
