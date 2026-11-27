#!/usr/bin/env python3
"""Regenerate the README's chart-type gallery between its markers.

  python3 scripts/build-readme.py [--check]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "chart-design"
sys.path.insert(0, str(SKILL / "scripts"))

from chartkit import registry  # noqa: E402

START, END = "<!-- types:start -->", "<!-- types:end -->"
ORDER = ("distribution", "correlation", "ranking", "part-to-whole", "evolution",
         "hierarchy", "network", "flow", "map", "process")
COLS = 4


def table() -> str:
    types = registry.load_types()
    mods = sorted(types.values(), key=lambda m: (ORDER.index(m.META["family"]), m.META["name"]))
    cells = []
    for m in mods:
        s = m.META["slug"]
        cells.append(
            f'<td width="25%" valign="top"><a href="skills/chart-design/references/type-{s}.md">'
            f'<img src="skills/chart-design/assets/thumbs/{s}.png" alt="{m.META["name"]}" width="100%"></a><br>'
            f'<b>{m.META["name"]}</b><br><sub>{m.META["family"]}</sub></td>')
    rows = ["<tr>" + "".join(cells[i:i + COLS]) + "</tr>" for i in range(0, len(cells), COLS)]
    return f"{START}\n<table>\n" + "\n".join(rows) + f"\n</table>\n{END}"


def main(argv=None) -> int:
    check = "--check" in (sys.argv[1:] if argv is None else argv)
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: table(), text, flags=re.S)
    if check:
        if new != text:
            print("STALE README.md type gallery: run python3 scripts/build-readme.py")
            return 1
        print("ok   README gallery is current")
        return 0
    path.write_text(new, encoding="utf-8")
    print("wrote README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
