#!/usr/bin/env python3
"""Build a Claude Desktop skill ZIP (Customize → Skills → Upload a skill).

  python3 scripts/build-claude-skill-zip.py           # writes dist/chart-design-claude-skill.zip
  python3 scripts/build-claude-skill-zip.py --check   # CI: fail if it would exceed the upload limit

Claude Desktop rejects ZIPs with more than 200 files, so the archive carries
SKILL.md, references, scripts, specs, geography and the light bar/line examples,
and leaves out the gallery, thumbnails and the other rendered examples (the
skill renders its own from the specs). Example specs other than bar and line
(which onboarding renders) are bundled into one assets/specs/all-specs.json
(slug → spec) to stay well under the limit.
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "chart-design"
LIMIT = 200
KEEP_EXAMPLES = {"example-bar.html", "example-line.html"}
KEEP_SPECS = {"bar.json", "line.json"}
BUNDLE = "assets/specs/all-specs.json"


def files() -> list[Path]:
    out = []
    for p in sorted(SKILL.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or p.suffix == ".pyc" or p.name == ".DS_Store":
            continue
        rel = p.relative_to(SKILL)
        if rel.parts[0] == "assets":
            if rel.parts[1] in ("thumbs",) or p.name == "index.html":
                continue
            if p.name.startswith("example-") and p.name not in KEEP_EXAMPLES:
                continue
            if rel.parts[1] == "specs" and p.name not in KEEP_SPECS:
                continue
        out.append(p)
    return out


def main(argv=None) -> int:
    check = "--check" in (sys.argv[1:] if argv is None else argv)
    chosen = files()
    count = len(chosen) + 1  # + the bundled specs file
    if count > LIMIT:
        print(f"FAIL {count} files; Claude Desktop accepts at most {LIMIT}")
        return 1
    if check:
        print(f"ok   {count} files (limit {LIMIT})")
        return 0
    out = ROOT / "dist" / "chart-design-claude-skill.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in chosen:
            z.write(p, Path("chart-design") / p.relative_to(SKILL))
        bundle = {sp.stem: json.loads(sp.read_text(encoding="utf-8"))
                  for sp in sorted((SKILL / "assets" / "specs").glob("*.json")) if sp.name not in KEEP_SPECS}
        z.writestr(f"chart-design/{BUNDLE}", json.dumps(bundle, indent=1, ensure_ascii=False))
    print(f"wrote {out.relative_to(ROOT)} ({count} files, {out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
