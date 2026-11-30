"""HTML shells for the three variants: light (default), dark, full editorial."""
from __future__ import annotations

from .svg import esc

_BASE_CSS = """
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--paper:{paper};--paper-2:{paper2};--ink:{ink};--muted:{muted};--soft:{soft};--rule:{rule};
--rule-solid:{rule_solid};--accent:{accent};--font-title:{f_title};--font-sans:{f_sans};--font-mono:{f_mono};color-scheme:{scheme}}}
body{{font-family:var(--font-sans);background:var(--paper);color:var(--ink);min-height:100vh;
display:flex;align-items:center;justify-content:center;padding:3rem 1rem}}
.frame{{max-width:{maxw}px;width:100%}}
.chart-container{{width:100%;overflow-x:auto}}
.eyebrow{{font-family:var(--font-mono);font-size:.66rem;font-weight:500;letter-spacing:.16em;
text-transform:uppercase;color:var(--soft);margin-bottom:.5rem}}
h1{{font-family:var(--font-title);font-size:clamp(1.5rem,2.4vw + .75rem,2.1rem);font-weight:{h1w};
letter-spacing:-.015em;line-height:1.15;color:var(--ink);margin-bottom:.4rem;max-width:44ch}}
.dek{{font-size:1rem;line-height:1.5;color:var(--muted);margin-bottom:1.25rem;max-width:68ch}}
svg{{width:100%;display:block}}
@media print{{.chart-container{{overflow-x:visible}}svg{{min-width:0!important}}}}
"""

_FULL_CSS = """
body{{align-items:flex-start;padding:4rem 1rem}}
.frame{{max-width:{maxw}px}}
header{{margin-bottom:1.5rem}}
figure{{border:1px solid var(--rule);border-radius:6px;padding:1rem;background:var(--paper)}}
.notes{{display:grid;grid-template-columns:1.1fr 1fr .9fr;gap:1rem;margin-top:1.5rem}}
.note{{border:1px solid var(--rule);border-radius:6px;padding:1rem 1.1rem;background:var(--paper-2)}}
.note h2{{font-family:var(--font-mono);font-size:.66rem;font-weight:500;letter-spacing:.16em;
text-transform:uppercase;color:var(--soft);margin-bottom:.5rem}}
.note p{{font-size:.92rem;line-height:1.55;color:var(--ink)}}
.note .dot{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:.45rem;vertical-align:1px}}
footer{{margin-top:2rem;font-family:var(--font-mono);font-size:.7rem;color:var(--soft);letter-spacing:.04em}}
@media (max-width:760px){{.notes{{grid-template-columns:1fr}}}}
"""


def _css(theme, width: int, full: bool) -> str:
    t = theme.c
    vals = dict(paper=t("paper"), paper2=t("paper-2"), ink=t("ink"), muted=t("muted"), soft=t("soft"),
                rule=t("rule"), rule_solid=t("rule-solid"), accent=t("accent"), f_title=t("font-title"),
                f_sans=t("font-sans"), f_mono=t("font-mono"), scheme=theme.mode,
                maxw=max(width, 960) + 40, h1w=400 if theme.kind("font-title") == "serif" else 650)
    css = _BASE_CSS.format(**vals)
    if full:
        css += _FULL_CSS.format(**vals)
    return css


def build(spec: dict, svg_markup: str, theme, width: int, meta: dict, variant: str) -> str:
    title = spec["title"]
    eyebrow = spec.get("eyebrow") or f"{meta['name']} · Chart Design"
    dek = spec.get("subtitle")
    fonts = (f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
             f'  <link href="{theme.fonts_link}" rel="stylesheet">') if theme.fonts_link else ""
    head = (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n  <meta charset="UTF-8">\n'
            f'  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f'  <title>{esc(title)}</title>\n  {fonts}\n  <style>{_css(theme, width, variant == "full")}</style>\n'
            f'</head>\n')
    chart = f'<div class="chart-container">\n{svg_markup}\n</div>'
    if variant != "full":
        body = (f'<body>\n  <div class="frame">\n    <p class="eyebrow">{esc(eyebrow)}</p>\n'
                f'    <h1>{esc(title)}</h1>\n' + (f'    <p class="dek">{esc(dek)}</p>\n' if dek else "") +
                f'    {chart}\n  </div>\n</body>\n</html>\n')
        return head + body
    notes = spec.get("notes", {})
    cards = [
        ("How to read it", notes.get("read") or meta.get("read", ""), theme.c("ink")),
        ("Why this chart", notes.get("why") or meta.get("why", ""), theme.c("accent")),
        ("Watch for", notes.get("watch") or meta.get("watch", ""), theme.c("soft")),
    ]
    cards_html = "".join(
        f'<section class="note"><h2><span class="dot" style="background:{c}"></span>{esc(h)}</h2><p>{esc(p)}</p></section>'
        for h, p, c in cards if p)
    body = (f'<body>\n  <div class="frame">\n    <header>\n      <p class="eyebrow">{esc(eyebrow)}</p>\n'
            f'      <h1>{esc(title)}</h1>\n' + (f'      <p class="dek">{esc(dek)}</p>\n' if dek else "") +
            f'    </header>\n    <figure>\n{chart}\n    </figure>\n'
            f'    <div class="notes">{cards_html}</div>\n'
            f'    <footer>{esc(meta["name"])} · Chart Design · Source: {esc(spec.get("source", ""))}</footer>\n'
            f'  </div>\n</body>\n</html>\n')
    return head + body
