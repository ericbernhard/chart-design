"""Core tests: formatting, scales, color, theme/profile resolution, verifiers, import digest.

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

from chartkit import color, fmt, scales, stats, theme  # noqa: E402
import import_data  # noqa: E402
import render  # noqa: E402
import self_check  # noqa: E402
import verify_marks  # noqa: E402


class FormatTests(unittest.TestCase):
    def test_si_and_grouping(self):
        self.assertEqual(fmt.format_number(25200, "si"), "25.2k")
        self.assertEqual(fmt.format_number(1_300_000, "si"), "1.3M")
        self.assertEqual(fmt.format_number(4200, "int"), "4,200")
        self.assertEqual(fmt.format_number(0.143, "pct"), "14%")
        self.assertEqual(fmt.format_number(-3.25, "fixed1"), "−3.2")
        self.assertEqual(fmt.format_number(1234.5, {"kind": "fixed2", "prefix": "$"}), "$1,234.50")

    def test_si_precision_zero_keeps_whole_number_zeros(self):
        # "$10k" once rendered as "$1k" (trailing zeros stripped from a whole number)
        self.assertEqual(fmt.format_number(10000, {"kind": "si", "prefix": "$", "precision": 0}), "$10k")
        self.assertEqual(fmt.format_number(100000, {"kind": "si", "precision": 0}), "100k")
        self.assertEqual(fmt.format_number(1_500_000, {"kind": "si", "precision": 0}), "2M")

    def test_negative_bar_label_clears_category_label(self):
        # a bar at exactly the nice domain floor (-10%) put its value label on its category label
        spec = {"type": "bar", "title": "t", "source": "s", "format": "pct", "options": {"sort": "none"},
                "data": [{"m": m, "v": v} for m, v in zip(["Jun", "Jul", "Aug", "Sep"], [0.12, 0.05, -0.10, 0.08])],
                "encoding": {"x": "m", "y": "v"}}
        with tempfile.TemporaryDirectory() as tmp:
            for orient in ("vertical", "horizontal"):
                p, out = Path(tmp) / f"{orient}.json", Path(tmp) / f"{orient}.html"
                p.write_text(json.dumps({**spec, "options": {"sort": "none", "orientation": orient}}))
                self.assertEqual(render.main([str(p), "-o", str(out)]), 0)
                html = out.read_text()
                val = re.search(r'<text x="([-\d.]+)" y="([-\d.]+)"[^>]*>−10%</text>', html)
                cat = re.search(r'<text x="([-\d.]+)" y="([-\d.]+)"[^>]*>Aug</text>', html)
                self.assertIsNotNone(val, orient)
                self.assertIsNotNone(cat, orient)
                if orient == "vertical":  # value label must sit above the category label row
                    self.assertLess(float(val.group(2)), float(cat.group(2)) - 11, orient)
                else:  # value label (end-anchored) must end right of the category label column
                    self.assertGreater(float(val.group(1)) - 30, float(cat.group(1)), orient)

    def test_tick_formatter_matches_step(self):
        self.assertEqual(fmt.tick_formatter(None, 5000)(25000), "25k")
        self.assertEqual(fmt.tick_formatter(None, 0.25)(0.75), "0.8")
        self.assertEqual(fmt.tick_formatter(None, 10)(40), "40")


class ScaleTests(unittest.TestCase):
    def test_nice_domain_and_zero(self):
        s = scales.Linear([8, 42], [400, 0], zero=True)
        self.assertEqual((s.d0, s.d1), (0, 50))
        self.assertEqual(s.ticks(), [0, 10, 20, 30, 40, 50])
        self.assertAlmostEqual(s(25), 200)

    def test_sqrt_area_proportional(self):
        s = scales.Sqrt(100, 20)
        a1, a2 = s(25) ** 2, s(100) ** 2
        self.assertAlmostEqual(a2 / a1, 4.0)

    def test_band_layout(self):
        b = scales.Band(["a", "b", "c"], [0, 300], padding_inner=0.2, padding_outer=0.1)
        self.assertLess(b("a"), b("b"))
        self.assertAlmostEqual(b.step * 0.8, b.bandwidth)

    def test_time_ticks_label_year(self):
        t = scales.Time(["2025-01", "2026-06"], [0, 900])
        labels = [lab for _, lab in t.ticks()]
        self.assertIn("Jan 2025", labels)
        self.assertIn("Jan 2026", labels)


class ColorTests(unittest.TestCase):
    def test_contrast_known_values(self):
        self.assertAlmostEqual(color.contrast("#000000", "#ffffff"), 21.0, places=1)
        self.assertAlmostEqual(color.contrast("#ffffff", "#ffffff"), 1.0, places=3)

    def test_translucent_composited(self):
        self.assertLess(color.contrast("rgba(0,0,0,0.1)", "#ffffff"), 1.5)

    def test_text_on_picks_readable(self):
        self.assertEqual(color.text_on("#0b3f6e", "#111111", "#fcfcfb"), "#fcfcfb")
        self.assertEqual(color.text_on("#f2f7fb", "#111111", "#fcfcfb"), "#111111")


class StatsTests(unittest.TestCase):
    def test_five_number(self):
        f = stats.five_number([1, 2, 3, 4, 5, 6, 7, 8, 100])
        self.assertEqual(f["median"], 5)
        self.assertEqual(f["outliers"], [100])

    def test_kde_integrates_to_one(self):
        vals = [1, 2, 2, 3, 3, 3, 4, 4, 5]
        xs = stats.linspace(-5, 11, 801)
        ys = stats.kde(vals, xs)
        area = sum(ys) * (xs[1] - xs[0])
        self.assertAlmostEqual(area, 1.0, places=2)

    def test_pca_explained_sums_below_one(self):
        cols = [[1, 2, 3, 4, 5, 6], [2, 4, 6, 8, 10, 12.5], [5, 3, 4, 1, 2, 0]]
        r = stats.pca(cols)
        self.assertGreater(r["explained"][0], 0.8)
        self.assertLessEqual(sum(r["explained"]), 1.0 + 1e-9)


class ThemeTests(unittest.TestCase):
    def test_shipped_guide_parses_both_skins(self):
        for mode in ("light", "dark"):
            t = theme.load_theme(mode)
            self.assertEqual(len(t.series), 6)
            self.assertTrue(t.c("accent").startswith("#"))

    def test_missing_token_is_an_error(self):
        text = (SKILL / "references" / "style-guide.md").read_text()
        broken = re.sub(r"^\| `accent` \|.*$", "", text, flags=re.M)
        with self.assertRaises(theme.StyleGuideError):
            theme.parse_style_guide(broken)

    def test_marker_resolution_and_slug_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / ".chart-design").write_text("profile: default\n")
            self.assertEqual(theme.resolve_style_path(cwd=proj), theme.DEFAULT_STYLE_GUIDE)
            (proj / ".chart-design").write_text("profile: ../../etc/passwd\n")
            with self.assertRaises(theme.StyleGuideError):
                theme.resolve_style_path(cwd=proj)
            (proj / ".chart-design").write_text("profile: acme\nrm -rf /\n")
            with self.assertRaises(theme.StyleGuideError):
                theme.resolve_style_path(cwd=proj)


class VerifierTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "bar.html"
        self.assertEqual(render.main([str(SKILL / "assets" / "specs" / "bar.json"), "-o", str(self.out)]), 0)

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_render_passes(self):
        self.assertEqual(verify_marks.check(self.out), [])
        self.assertEqual(self_check.check(self.out), [])

    def test_inflated_bar_is_caught(self):
        html = self.out.read_text()
        # whichever axis the shipped bar example uses, stretch its first length-encoded bar by 20%
        m = (re.search(r'(<rect [^>]*?height=")([\d.]+)("[^>]*data-enc="len-y")', html)
             or re.search(r'(<rect [^>]*?width=")([\d.]+)("[^>]*data-enc="len-x")', html))
        self.assertIsNotNone(m)
        lied = html.replace(m.group(0), f"{m.group(1)}{float(m.group(2)) * 1.2:.2f}{m.group(3)}", 1)
        self.out.write_text(lied)
        errs = verify_marks.check(self.out)
        self.assertTrue(any("lie factor" in e for e in errs), errs)

    def test_truncated_axis_is_caught(self):
        html = self.out.read_text().replace('data-baseline-zero="true"', 'data-baseline-zero="false"')
        self.out.write_text(html)
        self.assertTrue(any("zero" in e for e in verify_marks.check(self.out)))

    def test_script_and_missing_source_are_caught(self):
        html = self.out.read_text().replace("</body>", "<script>alert(1)</script></body>")
        html = html.replace('class="source"', 'class="x"')
        self.out.write_text(html)
        errs = " ".join(self_check.check(self.out))
        self.assertIn("script", errs)
        self.assertIn("source", errs)

    def test_spec_requires_source(self):
        spec = json.loads((SKILL / "assets" / "specs" / "bar.json").read_text())
        spec.pop("source")
        p = Path(self.tmp.name) / "nosrc.json"
        p.write_text(json.dumps(spec))
        self.assertEqual(render.main([str(p), "-o", str(Path(self.tmp.name) / "x.html")]), 2)

    def test_too_many_focus_items_rejected(self):
        spec = json.loads((SKILL / "assets" / "specs" / "bar.json").read_text())
        spec["focus"] = ["Enterprise", "Business", "Team"]
        p = Path(self.tmp.name) / "focus.json"
        p.write_text(json.dumps(spec))
        self.assertEqual(render.main([str(p), "-o", str(Path(self.tmp.name) / "x.html")]), 2)


class AngleTests(unittest.TestCase):
    def test_arc_sweep_matches_geometry(self):
        import math
        from chartkit import svg
        for a0, a1, r0 in ((0, 1.0, 0), (0.5, 4.0, 40), (1, 6.2, 0)):
            d = svg.arc_path(200, 200, r0, 100, a0, a1)
            self.assertAlmostEqual(verify_marks.arc_sweep(d), math.degrees(a1 - a0), places=1)

    def test_half_circle_wedges_measure_exactly(self):
        # chord-based asin lost ~0.07° near 180° and failed a 50.5% pie slice; atan2 about the center doesn't
        import math
        from chartkit import svg
        for frac in (0.495, 0.5, 0.505):
            d = svg.arc_path(480, 270, 0, 180, 0.4, 0.4 + 2 * math.pi * frac)
            self.assertAlmostEqual(verify_marks.arc_sweep(d), 360 * frac, delta=0.02)

    def test_widened_wedge_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pie.html"
            self.assertEqual(render.main([str(SKILL / "assets" / "specs" / "pie.json"), "-o", str(out)]), 0)
            self.assertEqual(verify_marks.check(out), [])
            html = out.read_text()
            m = re.search(r'<path d="M([-\d.]+),([-\d.]+) L([-\d.]+),([-\d.]+) A([-\d.]+),[-\d.]+ 0 0 1 ([-\d.]+),([-\d.]+) Z"[^>]*data-enc="angle"', html)
            if m is None:
                self.skipTest("pie wedge path shape differs; geometry test above still covers arc_sweep")
            cx, cy, r = float(m.group(1)), float(m.group(2)), float(m.group(5))
            import math
            # move the wedge's end point 15° further round the circle
            ex, ey = float(m.group(6)) - cx, float(m.group(7)) - cy
            ang = math.atan2(ey, ex) + math.radians(15)
            nx, ny = cx + r * math.cos(ang), cy + r * math.sin(ang)
            lied = html.replace(m.group(0), m.group(0).replace(f"{m.group(6)},{m.group(7)} Z", f"{nx:.2f},{ny:.2f} Z"))
            out.write_text(lied)
            self.assertTrue(any("lie factor" in e or "sums to" in e for e in verify_marks.check(out)))


class ImportTests(unittest.TestCase):
    def test_column_kinds_and_candidates(self):
        rows = [{"month": f"2025-{m:02d}", "region": r, "mrr": 1000 + m * 10, "state": "Texas"}
                for m in range(1, 13) for r in ("East", "West")]
        cols = [import_data.profile_column(n, [r[n] for r in rows]) for n in rows[0]]
        kinds = {c["name"]: c["kind"] for c in cols}
        self.assertEqual(kinds, {"month": "time", "region": "categoric", "mrr": "numeric", "state": "geographic"})
        types = [s for s, _ in import_data.candidates(cols[:3], len(rows))]
        self.assertIn("multi-line", types)

    def test_numeric_parsing(self):
        self.assertEqual(import_data._num("$1,234.5"), 1234.5)
        self.assertEqual(import_data._num("12%"), 12.0)
        self.assertIsNone(import_data._num("12 apples"))


if __name__ == "__main__":
    unittest.main()
