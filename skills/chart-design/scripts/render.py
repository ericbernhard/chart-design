#!/usr/bin/env python3
"""Render a chart spec (JSON) to one self-contained HTML + SVG file.

  python3 scripts/render.py spec.json -o out.html                # light (default)
  python3 scripts/render.py spec.json -o out.html --variant dark
  python3 scripts/render.py spec.json -o out.html --variant all  # out.html, out-dark.html, out-full.html
  python3 scripts/render.py --list                                # the 52 types

Stdlib only. The spec format is documented in references/spec-format.md.
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chartkit import compose, page, registry  # noqa: E402
from chartkit.ctx import SIZE_PRESETS, Ctx, SpecError  # noqa: E402
from chartkit.theme import StyleGuideError, load_theme  # noqa: E402

VARIANTS = ("light", "dark", "full")


def _coerce(v: str):
    s = v.strip()
    if s == "":
        return None
    try:
        return int(s) if s.lstrip("-").isdigit() else float(s.replace(",", ""))
    except ValueError:
        return s


def load_data_file(path: Path) -> list[dict]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise SpecError(f"{path}: data_file JSON must be a list of row objects")
        return data
    delim = "\t" if path.suffix.lower() in (".tsv", ".tab") else ","
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return [{k: _coerce(v or "") for k, v in row.items()} for row in csv.DictReader(fh, delimiter=delim)]


def load_spec(path: Path) -> dict:
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SpecError(f"{path}: not valid JSON ({exc})") from exc
    if not isinstance(spec, dict):
        raise SpecError(f"{path}: the spec must be a JSON object")
    for key in ("type", "title", "source"):
        if not spec.get(key):
            raise SpecError(f"{path}: `{key}` is required")
    if "data_file" in spec and "data" not in spec:
        spec["data"] = load_data_file((path.parent / spec["data_file"]).resolve())
    if "data" not in spec:
        raise SpecError(f"{path}: give `data` (inline rows) or `data_file` (CSV/TSV/JSON beside the spec)")
    return spec


def render_svg(spec: dict, mod, theme, slug: str, size_name: str | None = None) -> tuple[str, tuple[int, int]]:
    """One chart's <svg> markup and its pixel size (used by pages and by dashboard panels)."""
    meta = mod.META
    size_name = size_name or spec.get("size") or meta.get("size", "doc-inline")
    if size_name not in SIZE_PRESETS:
        raise SpecError(f"size {size_name!r} unknown; use one of {', '.join(SIZE_PRESETS)}")
    size = SIZE_PRESETS[size_name]
    ctx = Ctx(copy.deepcopy(spec), theme, size, slug, meta)  # a type may not leak spec edits into the next variant
    mod.render(ctx)
    desc = spec.get("description") or f"{meta['name']}: {spec['title']}"
    return compose.compose(ctx, spec.get("svg_title") or spec["title"][:60], desc), size


def render_variant(spec: dict, mod, variant: str, slug: str, style: str | None, system_fonts: bool) -> str:
    theme = load_theme("dark" if variant == "dark" else "light", style, system_fonts)
    var_slug = slug if variant == "light" else f"{slug}-{variant}"
    svg_markup, size = render_svg(spec, mod, theme, var_slug)
    return page.build(spec, svg_markup, theme, size[0], mod.META, variant)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="chart spec JSON")
    ap.add_argument("-o", "--out", help="output .html path (default: spec name with .html)")
    ap.add_argument("--variant", choices=(*VARIANTS, "all"), default="light")
    ap.add_argument("--style", help="style-guide.md to use instead of the resolved profile")
    ap.add_argument("--system-fonts", action="store_true", help="no Google Fonts link (offline)")
    ap.add_argument("--list", action="store_true", help="list chart types and exit")
    args = ap.parse_args(argv)

    types = registry.load_types()
    if args.list:
        for slug, mod in sorted(types.items(), key=lambda kv: (kv[1].META["family"], kv[0])):
            print(f"{mod.META['family']:<14} {slug:<22} {mod.META['best_for']}")
        print(f"\n{len(types)} types")
        return 0
    if not args.spec:
        ap.error("a spec path is required (or --list)")

    spec_path = Path(args.spec)
    try:
        spec = load_spec(spec_path)
        mod = types.get(spec["type"])
        if mod is None:
            raise SpecError(f"unknown type {spec['type']!r}; run render.py --list")
        out = Path(args.out) if args.out else spec_path.with_suffix(".html")
        slug = spec.get("slug") or out.stem
        variants = VARIANTS if args.variant == "all" else (args.variant,)
        for v in variants:
            target = out if (v == "light" or args.variant != "all") else out.with_name(f"{out.stem}-{v}{out.suffix}")
            html = render_variant(spec, mod, v, slug, args.style, args.system_fonts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(html, encoding="utf-8")
            print(f"wrote {target}")
    except (SpecError, StyleGuideError) as exc:
        print(f"render.py: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
