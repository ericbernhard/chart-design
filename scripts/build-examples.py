#!/usr/bin/env python3
"""Render every spec in skills/chart-design/assets/specs/ to its three example files.

  python3 scripts/build-examples.py           # write assets/example-<slug>{,-dark,-full}.html
  python3 scripts/build-examples.py --check   # CI: fail if any committed example is stale
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "chart-design"
sys.path.insert(0, str(SKILL / "scripts"))

import render  # noqa: E402


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    check = "--check" in args
    specs = sorted((SKILL / "assets" / "specs").glob("*.json"))
    stale, failed = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for spec in specs:
            slug = spec.stem
            out_dir = Path(tmp) if check else SKILL / "assets"
            out = out_dir / f"example-{slug}.html"
            rc = render.main([str(spec), "-o", str(out), "--variant", "all"])
            if rc:
                failed.append(slug)
                continue
            if check:
                for suffix in ("", "-dark", "-full"):
                    new = out_dir / f"example-{slug}{suffix}.html"
                    old = SKILL / "assets" / new.name
                    if not old.exists() or old.read_text(encoding="utf-8") != new.read_text(encoding="utf-8"):
                        stale.append(new.name)
    for s in failed:
        print(f"FAIL render {s}")
    for s in stale:
        print(f"STALE {s}: run python3 scripts/build-examples.py and commit")
    print(f"{len(specs)} specs, {len(failed)} failed, {len(stale)} stale")
    return 1 if (failed or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
