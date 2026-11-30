#!/usr/bin/env python3
"""Build the gallery page (skills/chart-design/assets/index.html) from the type registry.

  python3 scripts/build-gallery.py [--check]

Static HTML, no scripts: families as sections, each card with light/dark
thumbnails (<picture>, follows the viewer's color scheme) and links to the
light, dark and full examples and the type reference.
"""
from __future__ import annotations

import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "chart-design"
sys.path.insert(0, str(SKILL / "scripts"))

from chartkit import registry  # noqa: E402
from chartkit.theme import load_theme  # noqa: E402

REPO = "https://github.com/ericbernhard/chart-design"
FAMILY_TITLES = {
    "distribution": ("Distribution", "How one numeric variable is spread, alone or by group."),
    "correlation": ("Correlation", "How two or more numeric variables move together."),
    "ranking": ("Ranking", "One value per category, compared and ordered."),
    "part-to-whole": ("Part-to-whole", "Shares of a whole, alone or across groups."),
    "evolution": ("Evolution", "Change over time."),
    "hierarchy": ("Hierarchy", "Nested parts and the tree that holds them."),
    "network": ("Network", "Entities and the connections between them."),
    "flow": ("Flow", "A quantity moving between stages."),
    "map": ("Map", "Values in geographic space."),
    "process": ("Process", "Stages and schedules."),
}


def card(mod) -> str:
    m = mod.META
    slug = m["slug"]
    ref = f"{REPO}/blob/main/skills/chart-design/references/type-{slug}.md"
    return f"""
      <article class="card" id="{slug}">
        <a class="thumb" href="example-{slug}.html" aria-label="{escape(m['name'])}, light example">
          <picture>
            <source media="(prefers-color-scheme: dark)" srcset="thumbs/{slug}-dark.png">
            <img src="thumbs/{slug}.png" alt="{escape(m['name'])} example" loading="lazy" width="640" height="360">
          </picture>
        </a>
        <h3>{escape(m['name'])}</h3>
        <p>{escape(m['best_for'])}</p>
        <nav><a href="example-{slug}.html">light</a><a href="example-{slug}-dark.html">dark</a><a href="example-{slug}-full.html">full</a><a href="{ref}">reference</a></nav>
      </article>"""


AREAS = (("Sales", "Bookings, pipeline, win rate, deal size, cycle, quota."),
         ("Marketing", "MQLs, conversion, CAC, sourced pipeline, campaigns, traffic."),
         ("Operations", "Retention, churn, support, SLAs, capacity, cash."))


def _dash_card(spec_path: Path) -> str:
    slug = spec_path.stem
    d = json.loads(spec_path.read_text(encoding="utf-8"))
    name = d.get("eyebrow", slug).split("·")[0].strip()
    return f"""
      <article class="card wide" id="dashboard-{slug}">
        <a class="thumb" href="dashboard-{slug}.html" aria-label="{escape(name)}, light">
          <picture>
            <source media="(prefers-color-scheme: dark)" srcset="thumbs/dashboard-{slug}-dark.png">
            <img src="thumbs/dashboard-{slug}.png" alt="{escape(name)} preview" loading="lazy" width="640" height="360">
          </picture>
        </a>
        <h3>{escape(name)}</h3>
        <p>{escape(d["title"])}</p>
        <nav><a href="dashboard-{slug}.html">light</a><a href="dashboard-{slug}-dark.html">dark</a><a href="{REPO}/blob/main/skills/chart-design/assets/dashboards/{slug}.json">spec</a></nav>
      </article>"""


def _metric_card(spec_path: Path, types: dict) -> tuple[str, str]:
    slug = spec_path.stem
    d = json.loads(spec_path.read_text(encoding="utf-8"))
    area, _, name = (d.get("eyebrow") or f"Other · {slug}").partition("·")
    mod = types.get(d["type"])
    tname = mod.META["name"] if mod else d["type"]
    return area.strip(), f"""
      <article class="card" id="metric-{slug}">
        <a class="thumb" href="metrics/{slug}.html" aria-label="{escape(name.strip())}">
          <img src="thumbs/metric-{slug}.png" alt="{escape(name.strip())} chart" loading="lazy" width="640" height="360">
        </a>
        <h3>{escape(name.strip())}</h3>
        <p>{escape(tname)}: {escape(d["title"])}</p>
        <nav><a href="metrics/{slug}.html">chart</a><a href="{REPO}/blob/main/skills/chart-design/assets/metrics/{slug}.json">spec</a><a href="{REPO}/blob/main/skills/chart-design/references/metrics.md">playbook</a></nav>
      </article>"""


def build() -> str:
    types = registry.load_types()
    assets = SKILL / "assets"
    dashes = [_dash_card(sp) for sp in sorted((assets / "dashboards").glob("*.json"),
                                               key=lambda q: ["sales", "marketing", "operations"].index(q.stem)
                                               if q.stem in ("sales", "marketing", "operations") else 9)]
    by_area: dict[str, list] = {}
    for sp in sorted((assets / "metrics").glob("*.json")):
        area, html = _metric_card(sp, types)
        by_area.setdefault(area, []).append(html)
    biz_toc = (('<a href="#dashboards">Dashboards <span>%d</span></a>' % len(dashes)) if dashes else "") + "".join(
        f'<a href="#m-{a.lower()}">{a} metrics <span>{len(by_area[a])}</span></a>' for a, _ in AREAS if a in by_area)
    biz = (f'<section id="dashboards"><header><h2>Dashboards</h2><p>KPI tiles and chart panels on one page, '
           f'rendered by <code>render_dashboard.py</code>.</p></header><div class="grid dash">{"".join(dashes)}</div></section>'
           if dashes else "")
    biz += "".join(
        f'<section id="m-{a.lower()}"><header><h2>{a} metrics</h2><p>{desc}</p></header>'
        f'<div class="grid">{"".join(by_area[a])}</div></section>' for a, desc in AREAS if a in by_area)
    lt, dk = load_theme("light"), load_theme("dark")
    by_family: dict[str, list] = {}
    for mod in sorted(types.values(), key=lambda m: m.META["name"]):
        by_family.setdefault(mod.META["family"], []).append(mod)
    toc = biz_toc + "".join(f'<a href="#f-{f}">{FAMILY_TITLES[f][0]} <span>{len(by_family[f])}</span></a>'
                  for f in FAMILY_TITLES if f in by_family)
    sections = biz + "".join(
        f'<section id="f-{f}"><header><h2>{FAMILY_TITLES[f][0]}</h2><p>{FAMILY_TITLES[f][1]}</p></header>'
        f'<div class="grid">{"".join(card(m) for m in by_family[f])}</div></section>'
        for f in FAMILY_TITLES if f in by_family)

    def tokens(t):
        return (f"--paper:{t.c('paper')};--paper-2:{t.c('paper-2')};--ink:{t.c('ink')};--muted:{t.c('muted')};"
                f"--soft:{t.c('soft')};--rule:{t.c('rule')};--accent:{t.c('accent')};")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Chart Design gallery</title>
  <meta name="description" content="Sales, Marketing and Operations dashboards, a metric playbook and {len(types)} chart types, rendered as self-contained HTML + SVG.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="{lt.fonts_link}" rel="stylesheet">
  <style>
    *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
    :root{{{tokens(lt)}--font-title:{lt.c('font-title')};--font-sans:{lt.c('font-sans')};--font-mono:{lt.c('font-mono')};color-scheme:light dark}}
    @media (prefers-color-scheme: dark){{:root{{{tokens(dk)}}}}}
    body{{background:var(--paper);color:var(--ink);font-family:var(--font-sans);line-height:1.5}}
    .wrap{{max-width:1240px;margin:0 auto;padding:3.5rem 16px 4rem}}
    .eyebrow{{font-family:var(--font-mono);font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;color:var(--soft)}}
    h1{{font-family:var(--font-title);font-weight:650;font-size:clamp(2rem,4vw,3rem);letter-spacing:-.02em;line-height:1.1;margin:.4rem 0 .8rem}}
    .lede{{max-width:62ch;color:var(--muted);font-size:1.05rem}}
    .lede code{{font-family:var(--font-mono);font-size:.9em;background:var(--paper-2);padding:.1em .35em;border-radius:4px}}
    .toc{{display:flex;flex-wrap:wrap;gap:.5rem;margin:2rem 0 1rem}}
    .toc a{{font-family:var(--font-mono);font-size:.75rem;color:var(--ink);text-decoration:none;border:1px solid var(--rule);border-radius:999px;padding:.35rem .8rem}}
    .toc a:hover{{border-color:var(--accent);color:var(--accent)}}
    .toc span{{color:var(--soft)}}
    section{{margin-top:3rem}}
    section header{{border-top:1px solid var(--rule);padding-top:1rem;margin-bottom:1.25rem;display:flex;gap:1rem;align-items:baseline;flex-wrap:wrap}}
    h2{{font-family:var(--font-title);font-weight:600;font-size:1.5rem}}
    section header p{{color:var(--muted)}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:1.25rem}}
    .grid.dash{{grid-template-columns:repeat(auto-fill,minmax(360px,1fr))}}
    section header code{{font-family:var(--font-mono);font-size:.9em;background:var(--paper-2);padding:.1em .35em;border-radius:4px}}
    .card{{border:1px solid var(--rule);border-radius:6px;background:var(--paper);overflow:hidden;display:flex;flex-direction:column}}
    .thumb{{display:block;background:var(--paper);border-bottom:1px solid var(--rule)}}
    .thumb img{{display:block;width:100%;height:auto}}
    .card h3{{font-size:1rem;font-weight:600;margin:.8rem 1rem .2rem}}
    .card p{{font-size:.88rem;color:var(--muted);margin:0 1rem .8rem;flex:1}}
    .card nav{{display:flex;gap:.9rem;padding:.6rem 1rem .8rem;border-top:1px solid var(--rule)}}
    .card nav a{{font-family:var(--font-mono);font-size:.72rem;color:var(--ink)}}
    .card nav a:hover{{color:var(--accent)}}
    footer{{margin-top:4rem;font-family:var(--font-mono);font-size:.72rem;color:var(--soft)}}
    footer a{{color:var(--soft)}}
  </style>
</head>
<body>
  <main class="wrap">
    <p class="eyebrow">Chart Design · gallery</p>
    <h1>Sales, Marketing and Operations metrics, charted one honest way</h1>
    <p class="lede">Ready-made dashboards, a playbook that maps each business metric to its chart, and the {len(types)}
    chart types underneath. Every page is one self-contained HTML file with inline SVG, rendered from a JSON spec by
    <code>scripts/render.py</code> or <code>scripts/render_dashboard.py</code>. Marks are proportional to their values by
    construction and checked by <code>verify_marks.py</code>; value axes start at zero. Thumbnails follow your light or
    dark setting.</p>
    <nav class="toc" aria-label="Sections">{toc}</nav>
    {sections}
    <footer>Chart Design · MIT · <a href="{REPO}">{REPO.removeprefix("https://")}</a> · all example data is illustrative</footer>
  </main>
</body>
</html>
"""


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    html = build()
    out = SKILL / "assets" / "index.html"
    if "--check" in args:
        if not out.exists() or out.read_text(encoding="utf-8") != html:
            print("STALE assets/index.html: run python3 scripts/build-gallery.py and commit")
            return 1
        print("ok   gallery is current")
        return 0
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
