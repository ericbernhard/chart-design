"""Theme tokens, parsed from references/style-guide.md (the single source of truth).

Profile resolution mirrors the onboarding contract in references/profiles.md:
an explicit --style path wins, then a project `.chart-design` marker naming a
saved profile, then the installed style-guide.md.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[2]
DEFAULT_STYLE_GUIDE = SKILL_DIR / "references" / "style-guide.md"
PROFILE_HOME = Path(os.environ.get("CHART_DESIGN_HOME", Path.home() / ".chart-design")) / "profiles"
MARKER_NAME = ".chart-design"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")

_ROW_RE = re.compile(r"^\|\s*`(?P<role>[a-z0-9-]+)`\s*\|.*\|\s*`(?P<light>[^`]+)`\s*\|\s*`(?P<dark>[^`]+)`\s*\|\s*$")
_FONT_SOURCE_RE = re.compile(r"^Font source:\s*`(?P<value>web|system)`", re.M)

REQUIRED_ROLES = (
    "paper", "paper-2", "ink", "ink-strong", "muted", "soft", "rule", "rule-solid",
    "accent", "accent-tint", "link", "positive", "negative", "series-1", "series-2", "series-3", "series-4",
    "series-5", "series-6", "seq", "seq-alt", "div", "font-title", "font-sans", "font-mono",
)

# Known Google Fonts families -> their css2 query. The link carries only the ones the font tokens name.
WEB_FAMILIES = {
    "Inter": "Inter:wght@400;500;600;700",
    "Newsreader": "Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400",
    "IBM Plex Mono": "IBM+Plex+Mono:wght@400;500",
}
FONT_ROLES = ("font-title", "font-sans", "font-mono")


def font_kind(stack: str) -> str:
    """Classify a CSS font stack by its first family: 'mono', 'serif' or 'sans' (drives width estimates)."""
    first = stack.split(",")[0].strip().strip("'\"").lower()
    if "mono" in first or first in ("monospace", "menlo", "consolas", "courier", "courier new"):
        return "mono"
    serif_names = ("newsreader", "georgia", "iowan", "times", "garamond", "serif", "merriweather", "lora", "playfair")
    if first != "sans-serif" and any(n in first for n in serif_names) and "sans" not in first:
        return "serif"
    return "sans"


def google_fonts_link(tokens: dict) -> str | None:
    stacks = " ".join(tokens.get(r, "") for r in FONT_ROLES)
    fams = [q for name, q in WEB_FAMILIES.items() if f"'{name}'" in stacks or f'"{name}"' in stacks]
    if not fams:
        return None
    return "https://fonts.googleapis.com/css2?" + "&".join(f"family={q}" for q in fams) + "&display=swap"


class StyleGuideError(ValueError):
    """The style guide is missing a token or holds a malformed value."""


@dataclass(frozen=True)
class Theme:
    mode: str  # "light" | "dark"
    tokens: dict
    font_source: str = "web"
    source_path: str = ""
    series: tuple = field(default_factory=tuple)

    def c(self, role: str) -> str:
        try:
            return self.tokens[role]
        except KeyError as exc:
            raise StyleGuideError(f"style guide has no token `{role}`") from exc

    def ramp(self, role: str) -> list[str]:
        return [s.strip() for s in self.c(role).split(",") if s.strip()]

    def series_color(self, i: int) -> str:
        return self.series[i % len(self.series)]

    @property
    def fonts_link(self) -> str | None:
        return google_fonts_link(self.tokens) if self.font_source == "web" else None

    def kind(self, role: str) -> str:
        """'sans' | 'serif' | 'mono' for a font role, so layout measures it with the right estimate."""
        return font_kind(self.c(role))


def parse_style_guide(text: str, source: str = "<string>") -> tuple[dict, dict, str]:
    light, dark = {}, {}
    for line in text.splitlines():
        m = _ROW_RE.match(line.strip())
        if not m:
            continue
        light[m["role"]] = m["light"].strip()
        dark[m["role"]] = m["dark"].strip()
    missing = [r for r in REQUIRED_ROLES if r not in light]
    if missing:
        raise StyleGuideError(f"{source}: missing token rows for {', '.join(missing)}")
    fs = _FONT_SOURCE_RE.search(text)
    return light, dark, (fs["value"] if fs else "web")


def resolve_style_path(explicit: str | None = None, cwd: Path | None = None) -> Path:
    if explicit:
        p = Path(explicit).expanduser()
        if not p.is_file():
            raise StyleGuideError(f"--style file not found: {p}")
        return p
    here = (cwd or Path.cwd()).resolve()
    for d in (here, *here.parents):
        marker = d / MARKER_NAME
        if marker.is_file():
            return _profile_from_marker(marker)
    return DEFAULT_STYLE_GUIDE


def _profile_from_marker(marker: Path) -> Path:
    lines = [ln.strip() for ln in marker.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != 1 or not lines[0].startswith("profile:"):
        raise StyleGuideError(f"{marker}: expected exactly one line `profile: <slug>`")
    slug = lines[0].split(":", 1)[1].strip()
    if slug == "default":
        return DEFAULT_STYLE_GUIDE
    if not SLUG_RE.match(slug):
        raise StyleGuideError(f"{marker}: invalid profile slug {slug!r}")
    path = PROFILE_HOME / f"{slug}.md"
    if not path.is_file():
        raise StyleGuideError(f"{marker}: profile {slug!r} not found at {path}")
    return path


def load_theme(mode: str = "light", style_path: str | None = None, system_fonts: bool = False) -> Theme:
    path = resolve_style_path(style_path)
    light, dark, font_source = parse_style_guide(path.read_text(encoding="utf-8"), str(path))
    tokens = light if mode == "light" else dark
    series = tuple(tokens[f"series-{i}"] for i in range(1, 7))
    return Theme(
        mode=mode,
        tokens=dict(tokens),
        font_source="system" if system_fonts else font_source,
        source_path=str(path),
        series=series,
    )
