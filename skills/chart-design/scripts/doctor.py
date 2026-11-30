#!/usr/bin/env python3
"""Health check for an installed chart-design skill.

  python3 scripts/doctor.py

Checks Python, the resolved style guide, the palette contract, the type
registry, a chart and a dashboard render smoke test, both verifiers, and
(optional) Playwright.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))


def row(ok: bool | None, name: str, detail: str) -> bool:
    mark = {True: "ok  ", False: "FAIL", None: "warn"}[ok]
    print(f"{mark}  {name:<22} {detail}")
    return ok is not False


def main() -> int:
    good = True
    good &= row(sys.version_info >= (3, 9), "python", f"{sys.version.split()[0]} (needs 3.9+)")
    try:
        from chartkit.theme import load_theme, resolve_style_path

        path = resolve_style_path()
        load_theme("light")
        load_theme("dark")
        good &= row(True, "style guide", str(path))
    except Exception as exc:  # noqa: BLE001 - report any failure as a row
        good &= row(False, "style guide", f"{exc} → fix the token table or the .chart-design marker")
        return 1
    import verify_palette

    errs = verify_palette.check(None)
    good &= row(not errs, "palette", "contrast + CVD separation" if not errs else f"{errs[0]} (+{len(errs) - 1} more)")
    from chartkit import registry

    try:
        types = registry.load_types()
        good &= row(len(types) == 52, "chart types", f"{len(types)} registered (expects 52)")
    except ImportError as exc:
        good &= row(False, "chart types", str(exc))
        return 1
    import render
    import self_check
    import verify_marks

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "smoke.html"
        rc = render.main([str(SKILL / "assets" / "specs" / "bar.json"), "-o", str(out)])
        good &= row(rc == 0 and out.exists(), "render", "bar.json → smoke.html")
        if out.exists():
            sc = self_check.check(out)
            good &= row(not sc, "self_check", "accessible SVG contract" if not sc else sc[0])
            vm = verify_marks.check(out)
            good &= row(not vm, "verify_marks", "lie factor within 0.95–1.05" if not vm else vm[0])
        import render_dashboard

        dash = SKILL / "assets" / "dashboards" / "sales.json"
        dout = Path(tmp) / "dash.html"
        rc = render_dashboard.main([str(dash), "-o", str(dout)]) if dash.exists() else 1
        errs = (self_check.check(dout) + verify_marks.check(dout)) if dout.exists() else ["no output"]
        good &= row(rc == 0 and not errs, "dashboard", "sales.json → KPI tiles + panels" if not errs else errs[0])
    try:
        import playwright  # noqa: F401

        row(True, "playwright", "PNG export and visual review available")
    except ImportError:
        row(None, "playwright", "optional: pip install playwright && python3 -m playwright install chromium")
    print("\nhealthy" if good else "\nproblems found")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
