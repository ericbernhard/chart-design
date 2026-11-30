"""Dashboard and KPI tile tests: change math, good/bad coloring, spec errors, and that the
checkers catch a dishonest panel or a color-only change.

  python3 -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "chart-design"
sys.path.insert(0, str(SKILL / "scripts"))

from chartkit import kpi  # noqa: E402
from chartkit.ctx import SpecError  # noqa: E402
from chartkit.theme import load_theme  # noqa: E402
import render_dashboard  # noqa: E402
import self_check  # noqa: E402
import verify_marks  # noqa: E402

DASHES = sorted((SKILL / "assets" / "dashboards").glob("*.json"))


class ChangeTests(unittest.TestCase):
    def change(self, **k):
        return kpi._change(k, 0)

    def test_pct_up_is_good_by_default(self):
        self.assertEqual(self.change(value=110, compare={"value": 100}), ("▲ +10.0% vs prior period", "positive"))

    def test_down_is_good_for_churn(self):
        text, role = self.change(value=0.011, good="down", compare={"value": 0.014, "as": "pts", "label": "vs Q3 2025"})
        self.assertEqual(text, "▼ −0.3 pts vs Q3 2025")
        self.assertEqual(role, "positive")

    def test_cost_rising_is_bad(self):
        _, role = self.change(value=160, good="down", compare={"value": 150})
        self.assertEqual(role, "negative")

    def test_attainment(self):
        self.assertEqual(self.change(value=4.2e6, compare={"value": 3.9e6, "as": "attain", "label": "of plan"}),
                         ("108% of plan", "positive"))
        self.assertEqual(self.change(value=3.5e6, compare={"value": 3.9e6, "as": "attain", "label": "of plan"})[1],
                         "negative")

    def test_abs_uses_tile_format(self):
        text, _ = self.change(value=62, good="down", format={"kind": "int", "suffix": " days"},
                              compare={"value": 71, "as": "abs", "label": "vs LY"})
        self.assertEqual(text, "▼ −9 days vs LY")

    def test_neutral_and_flat_are_grey(self):
        self.assertEqual(self.change(value=5, good="neutral", compare={"value": 4})[1], "soft")
        self.assertEqual(self.change(value=5, compare={"value": 5}), ("no change vs prior period", "soft"))

    def test_bad_inputs_raise(self):
        with self.assertRaises(SpecError):
            self.change(value=5, compare={"value": 0})
        with self.assertRaises(SpecError):
            self.change(value=5, compare={"value": 4, "as": "ratio"})
        with self.assertRaises(SpecError):
            self.change(value=5, good="sideways", compare={"value": 4})


class RowTests(unittest.TestCase):
    def setUp(self):
        self.theme = load_theme("light")

    def test_headline_leads_and_is_unique(self):
        html = kpi.row([{"label": "A", "value": 1}, {"label": "B", "value": 2, "headline": True}], self.theme)
        self.assertLess(html.index("B</p>"), html.index("A</p>"))
        with self.assertRaises(SpecError):
            kpi.row([{"label": "A", "value": 1, "headline": True}, {"label": "B", "value": 2, "headline": True}], self.theme)

    def test_too_many_tiles(self):
        with self.assertRaises(SpecError):
            kpi.row([{"label": str(i), "value": i} for i in range(7)], self.theme)

    def test_sparkline_has_text_alternative(self):
        html = kpi.tile({"label": "ARR", "value": 3, "spark": [1, 2, 3]}, 0, self.theme)
        self.assertIn('role="img"', html)
        self.assertIn('aria-label="ARR trend over 3 periods, from 1 to 3"', html)


class ShippedDashboardTests(unittest.TestCase):
    def test_every_shipped_dashboard_renders_and_passes(self):
        self.assertTrue(DASHES, "no dashboards shipped")
        with tempfile.TemporaryDirectory() as tmp:
            for spec in DASHES:
                out = Path(tmp) / f"{spec.stem}.html"
                self.assertEqual(render_dashboard.main([str(spec), "-o", str(out), "--variant", "all"]), 0, spec.name)
                for f in (out, out.with_name(f"{spec.stem}-dark.html")):
                    self.assertEqual(self_check.check(f), [], f.name)
                    self.assertEqual(verify_marks.check(f), [], f.name)

    def test_shipped_tiles_reconcile_with_sparklines(self):
        for spec in DASHES:
            for k in json.loads(spec.read_text())["kpis"]:
                if k.get("spark"):
                    self.assertAlmostEqual(k["spark"][-1], k["value"], msg=f"{spec.stem}: {k['label']} spark ends elsewhere")


class DashboardCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "sales.html"
        self.assertEqual(render_dashboard.main([str(SKILL / "assets" / "dashboards" / "sales.json"), "-o", str(self.out)]), 0)

    def tearDown(self):
        self.tmp.cleanup()

    def test_inflated_panel_bar_is_caught(self):
        html = self.out.read_text()
        m = re.search(r'(<rect [^>]*?width=")([\d.]+)("[^>]*data-enc="len-x")', html)
        self.assertIsNotNone(m)
        self.out.write_text(html.replace(m.group(0), f"{m.group(1)}{float(m.group(2)) * 1.3:.2f}{m.group(3)}", 1))
        self.assertTrue(any("lie factor" in e and "panel" in e for e in verify_marks.check(self.out)))

    def test_color_only_change_is_caught(self):
        html = re.sub(r'(<p class="kpi-change positive">)▲ \+', r"\1", self.out.read_text(), count=1)
        self.out.write_text(html)
        self.assertTrue(any("color alone" in e for e in self_check.check(self.out)))

    def test_missing_page_source_is_caught(self):
        self.out.write_text(self.out.read_text().replace('<footer class="source">Source: ', '<footer class="source">'))
        self.assertTrue(any("page-level source" in e for e in self_check.check(self.out)))

    def test_too_many_panels_rejected(self):
        d = json.loads((SKILL / "assets" / "dashboards" / "sales.json").read_text())
        d["panels"] = d["panels"] * 2
        p = Path(self.tmp.name) / "big.json"
        p.write_text(json.dumps(d))
        self.assertEqual(render_dashboard.main([str(p), "-o", str(Path(self.tmp.name) / "big.html")]), 2)


if __name__ == "__main__":
    unittest.main()
