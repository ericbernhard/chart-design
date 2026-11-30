#!/usr/bin/env python3
"""Render a dashboard spec (JSON) to one self-contained HTML file: KPI tiles + chart panels.

  python3 scripts/render_dashboard.py dash.json -o out.html               # light (default)
  python3 scripts/render_dashboard.py dash.json -o out.html --variant all # out.html + out-dark.html

A dashboard is a takeaway title, one row of up to 6 KPI tiles (one may be the
headline), and chart panels in a two-column grid. Each panel is an ordinary chart
spec (inline under `spec`, or `spec_file` relative to the dashboard file), rendered
at the `panel` size (or `panel-wide` with `"span": 2`). The format is documented in
references/dashboards.md. Stdlib only.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chartkit import kpi as kpilib  # noqa: E402
from chartkit import registry  # noqa: E402
from chartkit.ctx import SpecError  # noqa: E402
from chartkit.svg import esc  # noqa: E402
from chartkit.theme import StyleGuideError, load_theme  # noqa: E402
from render import load_spec, render_svg  # noqa: E402

MAX_PANELS = 6

_CSS = """
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--paper:{paper};--paper-2:{paper2};--ink:{ink};--muted:{muted};--soft:{soft};--rule:{rule};
--rule-solid:{rule_solid};--accent:{accent};--positive:{positive};--negative:{negative};
--font-title:{f_title};--font-sans:{f_sans};--font-mono:{f_mono};color-scheme:{scheme}}}
body{{font-family:var(--font-sans);background:var(--paper);color:var(--ink);line-height:1.45}}
.dash{{max-width:1320px;margin:0 auto;padding:2.5rem 16px 3rem}}
.eyebrow{{font-family:var(--font-mono);font-size:.68rem;font-weight:500;letter-spacing:.16em;
text-transform:uppercase;color:var(--soft);margin-bottom:.45rem}}
h1{{font-family:var(--font-title);font-size:clamp(1.4rem,1.6vw + .9rem,2rem);font-weight:{h1w};
letter-spacing:-.015em;line-height:1.2;max-width:60ch;margin-bottom:.35rem}}
.dek{{color:var(--muted);max-width:80ch;margin-bottom:1.5rem}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(176px,1fr));gap:12px;margin-bottom:24px}}
.kpi{{background:var(--paper-2);border:1px solid var(--rule);border-radius:6px;padding:14px 16px;
display:flex;flex-direction:column;gap:2px;min-width:0}}
.kpi.headline{{grid-column:span 2;border-color:var(--accent);border-width:1.5px}}
.kpi-label{{font-size:.8rem;font-weight:600;color:var(--muted)}}
.kpi-value{{font-family:var(--font-title);font-size:2.25rem;font-weight:700;line-height:1.1;
letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:var(--ink)}}
.kpi.headline .kpi-value{{font-size:3rem;color:var(--accent)}}
.kpi-change{{font-family:var(--font-mono);font-size:14px;font-weight:700}}
.kpi-change.positive{{color:var(--positive)}}.kpi-change.negative{{color:var(--negative)}}
.kpi-change.soft{{color:var(--soft);font-weight:500}}
.kpi-note{{font-size:.75rem;color:var(--soft)}}
.spark{{margin-top:6px;display:block}}
.panels{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}}
.panel{{border:1px solid var(--rule);border-radius:6px;padding:15px;background:var(--paper);min-width:0}}
.panel.wide{{grid-column:1 / -1}}
.panel h2{{font-family:var(--font-title);font-size:1.05rem;font-weight:{h2w};line-height:1.3;margin-bottom:.15rem}}
.panel .sub{{font-size:.85rem;color:var(--muted);margin-bottom:.6rem}}
.chart-container{{width:100%;overflow-x:auto}}
.chart-container svg{{width:100%;display:block}}
footer{{margin-top:1.75rem;font-family:var(--font-mono);font-size:.7rem;color:var(--soft);letter-spacing:.04em}}
@media (max-width:900px){{.panels{{grid-template-columns:1fr}}.kpi.headline{{grid-column:auto}}}}
@media print{{.chart-container{{overflow-x:visible}}.chart-container svg{{min-width:0!important}}}}
"""


def _css(theme) -> str:
    t = theme.c
    serif = theme.kind("font-title") == "serif"
    return _CSS.format(
        paper=t("paper"), paper2=t("paper-2"), ink=t("ink"), muted=t("muted"), soft=t("soft"), rule=t("rule"),
        rule_solid=t("rule-solid"), accent=t("accent"), positive=t("positive"), negative=t("negative"),
        f_title=t("font-title"), f_sans=t("font-sans"), f_mono=t("font-mono"), scheme=theme.mode,
        h1w=400 if serif else 650, h2w=400 if serif else 600)


def _panel_spec(panel: dict, i: int, base: Path) -> dict:
    if "spec" in panel and "spec_file" in panel:
        raise SpecError(f"panels[{i}]: give `spec` or `spec_file`, not both")
    if "spec_file" in panel:
        return load_spec((base / panel["spec_file"]).resolve())
    spec = panel.get("spec")
    if not isinstance(spec, dict):
        raise SpecError(f"panels[{i}]: needs `spec` (an inline chart spec) or `spec_file`")
    for key in ("type", "title", "source"):
        if not spec.get(key):
            raise SpecError(f"panels[{i}].spec: `{key}` is required")
    if "data" not in spec:
        raise SpecError(f"panels[{i}].spec: `data` is required")
    return spec


def build(dash: dict, base: Path, variant: str, slug: str, style: str | None, system_fonts: bool) -> str:
    for key in ("title", "source"):
        if not dash.get(key):
            raise SpecError(f"dashboard `{key}` is required")
    panels = dash.get("panels", [])
    if len(panels) > MAX_PANELS:
        raise SpecError(f"{len(panels)} panels; a dashboard holds {MAX_PANELS} at most. Split it or cut the weakest.")
    if not panels and not dash.get("kpis"):
        raise SpecError("a dashboard needs `kpis`, `panels` or both")
    theme = load_theme("dark" if variant == "dark" else "light", style, system_fonts)
    types = registry.load_types()
    var = "" if variant == "light" else f"-{variant}"
    cards = []
    for i, panel in enumerate(panels):
        spec = _panel_spec(panel, i, base)
        mod = types.get(spec["type"])
        if mod is None:
            raise SpecError(f"panels[{i}]: unknown type {spec['type']!r}; run render.py --list")
        wide = panel.get("span", 1) == 2
        size = spec.get("size") if spec.get("size", "").startswith("panel") else ("panel-wide" if wide else "panel")
        svg_markup, _ = render_svg(spec, mod, theme, f"{slug}-p{i + 1}{var}", size)
        sub = f'<p class="sub">{esc(spec["subtitle"])}</p>' if spec.get("subtitle") else ""
        cards.append(f'<section class="panel{" wide" if wide else ""}"><h2>{esc(spec["title"])}</h2>{sub}'
                     f'<div class="chart-container">{svg_markup}</div></section>')
    fonts = (f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
             f'  <link href="{theme.fonts_link}" rel="stylesheet">') if theme.fonts_link else ""
    eyebrow = dash.get("eyebrow") or "Dashboard · Chart Design"
    dek = f'<p class="dek">{esc(dash["subtitle"])}</p>' if dash.get("subtitle") else ""
    kpis = kpilib.row(dash["kpis"], theme) if dash.get("kpis") else ""
    foot = " · ".join(b for b in (f"Source: {dash['source']}", dash.get("period"), dash.get("note")) if b)
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n  <meta charset="UTF-8">\n'
            f'  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f'  <title>{esc(dash["title"])}</title>\n  {fonts}\n  <style>{_css(theme)}</style>\n</head>\n'
            f'<body>\n<main class="dash" data-dashboard="{esc(slug)}">\n'
            f'  <p class="eyebrow">{esc(eyebrow)}</p>\n  <h1>{esc(dash["title"])}</h1>\n  {dek}\n'
            f'  {kpis}\n  <div class="panels">{"".join(cards)}</div>\n'
            f'  <footer class="source">{esc(foot)}</footer>\n</main>\n</body>\n</html>\n')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", help="dashboard spec JSON")
    ap.add_argument("-o", "--out", help="output .html (default: spec name with .html)")
    ap.add_argument("--variant", choices=("light", "dark", "all"), default="light")
    ap.add_argument("--style", help="style-guide.md to use instead of the resolved profile")
    ap.add_argument("--system-fonts", action="store_true", help="no Google Fonts link (offline)")
    args = ap.parse_args(argv)
    path = Path(args.spec)
    out = Path(args.out) if args.out else path.with_suffix(".html")
    try:
        import json
        try:
            dash = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SpecError(f"{path}: not valid JSON ({exc})") from exc
        slug = dash.get("slug") or out.stem
        variants = ("light", "dark") if args.variant == "all" else (args.variant,)
        for v in variants:
            target = out if (v == "light" or args.variant != "all") else out.with_name(f"{out.stem}-{v}{out.suffix}")
            html = build(dash, path.parent, v, slug, args.style, args.system_fonts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(html, encoding="utf-8")
            print(f"wrote {target}")
    except (SpecError, StyleGuideError) as exc:
        print(f"render_dashboard.py: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
