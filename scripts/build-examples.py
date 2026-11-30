#!/usr/bin/env python3
"""Render every committed spec to its example files.

  python3 scripts/build-examples.py           # write them
  python3 scripts/build-examples.py --check   # CI: fail if any committed render is stale

  assets/specs/<slug>.json       -> assets/example-<slug>{,-dark,-full}.html  (the 52 chart types)
  assets/dashboards/<slug>.json  -> assets/dashboard-<slug>{,-dark}.html      (KPI tiles + panels)
  assets/metrics/<slug>.json     -> assets/metrics/<slug>.html                (metric playbook, light)
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "chart-design"
sys.path.insert(0, str(SKILL / "scripts"))

import render  # noqa: E402
import render_dashboard  # noqa: E402


def _jobs():
    """(name, render-fn(out_path) -> rc, [(rendered file name relative to assets/)])"""
    assets = SKILL / "assets"
    for spec in sorted((assets / "specs").glob("*.json")):
        files = [f"example-{spec.stem}{x}.html" for x in ("", "-dark", "-full")]
        yield spec.stem, lambda out, s=spec: render.main([str(s), "-o", str(out / f"example-{s.stem}.html"), "--variant", "all"]), files
    for spec in sorted((assets / "dashboards").glob("*.json")):
        files = [f"dashboard-{spec.stem}{x}.html" for x in ("", "-dark")]
        yield (f"dashboard {spec.stem}",
               lambda out, s=spec: render_dashboard.main([str(s), "-o", str(out / f"dashboard-{s.stem}.html"), "--variant", "all"]),
               files)
    for spec in sorted((assets / "metrics").glob("*.json")):
        files = [f"metrics/{spec.stem}.html"]
        yield f"metric {spec.stem}", lambda out, s=spec: render.main([str(s), "-o", str(out / "metrics" / f"{s.stem}.html")]), files


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    check = "--check" in args
    stale, failed, n = [], [], 0
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) if check else SKILL / "assets"
        (out_dir / "metrics").mkdir(exist_ok=True)
        for name, run, files in _jobs():
            n += 1
            if run(out_dir):
                failed.append(name)
                continue
            if check:
                for f in files:
                    new, old = out_dir / f, SKILL / "assets" / f
                    if not old.exists() or old.read_text(encoding="utf-8") != new.read_text(encoding="utf-8"):
                        stale.append(f)
    for s in failed:
        print(f"FAIL render {s}")
    for s in stale:
        print(f"STALE {s}: run python3 scripts/build-examples.py and commit")
    print(f"{n} specs, {len(failed)} failed, {len(stale)} stale")
    return 1 if (failed or stale) else 0


if __name__ == "__main__":
    sys.exit(main())
