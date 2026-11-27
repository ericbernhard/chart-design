"""Catalog completeness: every registered type ships its full set, and the docs agree.

  python3 -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "chart-design"
sys.path.insert(0, str(SKILL / "scripts"))

from chartkit import registry  # noqa: E402

EXPECTED = 52
REQUIRED_SECTIONS = ("**Best for:**", "**Decision-tree route:**", "**Encoding:**", "## Spec",
                     "## Layout conventions", "## Anti-patterns", "## Switch to")
AVOID_TYPES = {"pie", "radar", "scatter-3d", "pca", "bubble"}
HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.types = registry.load_types()
        cls.skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""

    def test_count(self):
        self.assertEqual(len(self.types), EXPECTED, sorted(self.types))

    def test_every_type_ships_its_files(self):
        for slug in self.types:
            with self.subTest(slug=slug):
                self.assertTrue((SKILL / "references" / f"type-{slug}.md").exists(), "type reference")
                self.assertTrue((SKILL / "assets" / "specs" / f"{slug}.json").exists(), "spec")
                for suffix in ("", "-dark", "-full"):
                    self.assertTrue((SKILL / "assets" / f"example-{slug}{suffix}.html").exists(), f"example{suffix}")
                for suffix in ("", "-dark"):
                    self.assertTrue((SKILL / "assets" / "thumbs" / f"{slug}{suffix}.png").exists(), f"thumb{suffix}")

    def test_type_references_have_required_sections(self):
        for slug in self.types:
            text = (SKILL / "references" / f"type-{slug}.md").read_text(encoding="utf-8")
            with self.subTest(slug=slug):
                for section in REQUIRED_SECTIONS:
                    self.assertIn(section, text)
                if slug in AVOID_TYPES:
                    self.assertIn("## When this chart is allowed", text)

    def test_reference_links_resolve(self):
        for ref in (SKILL / "references").glob("*.md"):
            for target in re.findall(r"\]\(([^)#:]+\.md)(?:#[^)]*)?\)", ref.read_text(encoding="utf-8")):
                with self.subTest(ref=ref.name, target=target):
                    self.assertTrue((ref.parent / target).resolve().exists())

    def test_skill_md_routes_every_type(self):
        linked = set(re.findall(r"references/type-([a-z0-9-]+)\.md", self.skill_md))
        self.assertEqual(linked, set(self.types))
        for target in re.findall(r"\]\((references/[^)#]+)", self.skill_md):
            self.assertTrue((SKILL / target).exists(), target)

    def test_specs_disclose_and_title(self):
        for slug in self.types:
            spec = json.loads((SKILL / "assets" / "specs" / f"{slug}.json").read_text(encoding="utf-8"))
            with self.subTest(slug=slug):
                self.assertEqual(spec["type"], slug)
                self.assertTrue(spec.get("source"))
                self.assertLessEqual(len(spec.get("focus", [])), 2)
                self.assertLessEqual(len(spec.get("annotations", [])), 2)

    def test_type_modules_use_tokens_not_hex(self):
        for path in (SKILL / "scripts" / "chartkit" / "types").glob("*.py"):
            src = path.read_text(encoding="utf-8")
            code = "\n".join(line for line in src.splitlines() if not line.lstrip().startswith("#"))
            code = re.sub(r'""".*?"""', "", code, flags=re.S)
            with self.subTest(module=path.name):
                self.assertEqual(HEX_RE.findall(code), [])

    def test_readme_lists_every_type(self):
        if not self.readme:
            self.skipTest("README.md not written yet")
        for slug, mod in self.types.items():
            with self.subTest(slug=slug):
                self.assertIn(f"type-{slug}.md", self.readme)


if __name__ == "__main__":
    unittest.main()
