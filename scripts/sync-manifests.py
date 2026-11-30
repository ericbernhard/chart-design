#!/usr/bin/env python3
"""Write every host manifest from one source of truth, so names, versions and descriptions never drift.

  python3 scripts/sync-manifests.py           # write
  python3 scripts/sync-manifests.py --check   # CI: fail if any manifest differs

Hosts: Claude Code (.claude-plugin), Codex (.codex-plugin + .agents/plugins),
Factory Droid (.factory-plugin), Qoder (.qoder-plugin). GitHub Copilot and the
skills CLI read .claude-plugin/marketplace.json and skills/ directly.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2.0.0"
NAME = "chart-design"
REPO = "https://github.com/ericbernhard/chart-design"
AUTHOR = {"name": "Eric Bernhard", "url": "https://github.com/ericbernhard"}
DESCRIPTION = (
    "Chart Sales, Marketing and Operations metrics honestly, in one clean business style, as self-contained "
    "HTML + SVG files. A metric playbook maps ~40 metrics (win rate, pipeline coverage, bookings vs quota, MQLs, "
    "CAC, NRR, churn, cohort retention, SLAs) to the right chart; KPI tiles and one-page dashboards; 52 chart "
    "types underneath. Every mark is checked proportional to its value and every value axis starts at zero. "
    "Imports CSV, TSV, JSON and Google Sheets; exports SVG and PNG."
)
KEYWORDS = ["charts", "data-visualization", "dashboards", "kpi", "sales-metrics", "marketing-metrics",
            "saas-metrics", "svg", "dataviz", "accessibility", "csv", "google-sheets"]
GALLERY = "https://ericbernhard.github.io/chart-design/"

BASE = {"name": NAME, "description": DESCRIPTION, "version": VERSION, "author": AUTHOR, "homepage": GALLERY,
        "repository": REPO, "license": "MIT", "keywords": KEYWORDS}


def manifests() -> dict[str, dict]:
    codex = {**BASE, "skills": "./skills/", "interface": {
        "displayName": "Chart Design",
        "shortDescription": "Chart Sales, Marketing and Ops metrics",
        "longDescription": (
            "Chart Design turns Sales, Marketing and Operations data into charts and one-page dashboards in one "
            "clean business style: white paper, slate for context, one navy accent for the point, green and red "
            "only for good and bad change. Each is one self-contained HTML file with inline SVG that opens in any "
            "browser and exports to SVG or PNG.\n\n"
            "A metric playbook covers about 40 metrics (bookings vs quota, pipeline coverage, win rate, sales "
            "cycle, MQLs, MQL to SQL, CAC, CAC payback, NRR, GRR, churn, cohort retention, first response time, "
            "DSO and more): what each means, the chart that shows it, the usual way it gets charted badly, and a "
            "ready spec. Dashboards put one headline number first, then KPI tiles with their change vs plan or "
            "last year, then up to six chart panels.\n\n"
            "It picks the chart from the shape of your data (variable types first, then the perceptual hierarchy: "
            "position, length, angle, area, color), titles it with the takeaway, reserves the accent for the one "
            "or two things that matter, and refuses the classic lies: truncated bar axes, area for 1-D data, raw "
            "counts on a choropleth. A verifier measures every bar, bubble and wedge against its value.\n\n"
            "52 chart types: histogram, density, box plot, violin, strip, ridgeline, scatter, bubble, hexbin, 2D "
            "density, connected scatter, 3D scatter, correlogram, PCA biplot, parallel coordinates, radar, heatmap, "
            "bar, lollipop, dot plot, circular bar, pie, grouped bar, stacked bar, percent stacked bar, mosaic, "
            "line, multi-line, area, stacked area, percent stacked area, streamgraph, slope, sparkline, small "
            "multiples, dendrogram, network, arc diagram, chord, adjacency matrix, Sankey, treemap, sunburst, "
            "icicle, choropleth, bubble map, connection map, hexbin map, cartogram, Gantt, funnel and bullet."),
        "developerName": "Eric Bernhard",
        "category": "Creativity",
        "capabilities": ["Read", "Write"],
        "websiteURL": GALLERY,
        "supportURL": f"{REPO}/issues",
        "privacyPolicyURL": f"{REPO}/blob/main/PRIVACY.md",
        "termsOfServiceURL": f"{REPO}/blob/main/LICENSE",
        "defaultPrompt": ["Build a Q3 sales dashboard from this pipeline export.",
                          "What chart should I use for NRR and churn by quarter?",
                          "Chart this CSV and tell me what it shows."],
        "brandColor": "#1b1464",
        "logo": "./assets/logo.png",
        "composerIcon": "./assets/composer-icon.png",
    }}
    return {
        ".claude-plugin/plugin.json": BASE,
        ".claude-plugin/marketplace.json": {"name": NAME, "metadata": {"description": DESCRIPTION},
                                            "owner": {"name": AUTHOR["name"]},
                                            "plugins": [{"name": NAME, "source": "./"}]},
        ".codex-plugin/plugin.json": codex,
        ".agents/plugins/marketplace.json": {"name": NAME, "interface": {"displayName": "Chart Design"},
                                             "plugins": [{"name": NAME, "source": {"source": "local", "path": "./"},
                                                          "policy": {"installation": "AVAILABLE",
                                                                     "authentication": "ON_INSTALL"},
                                                          "category": "Creativity"}]},
        ".factory-plugin/plugin.json": BASE,
        ".factory-plugin/marketplace.json": {"name": NAME, "plugins": [{"name": NAME, "source": "./"}]},
        ".qoder-plugin/plugin.json": {**BASE, "commands": "./commands/", "skills": "./skills/"},
    }


def main(argv=None) -> int:
    check = "--check" in (sys.argv[1:] if argv is None else argv)
    bad = []
    for rel, data in manifests().items():
        path = ROOT / rel
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                bad.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {rel}")
    skill_md = (ROOT / "skills" / NAME / "SKILL.md").read_text(encoding="utf-8")
    if f'version: "{VERSION.rsplit(".", 1)[0]}"' not in skill_md:
        bad.append(f"SKILL.md metadata.version should be {VERSION.rsplit('.', 1)[0]}")
    for b in bad:
        print(f"DRIFT {b}: run python3 scripts/sync-manifests.py")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
