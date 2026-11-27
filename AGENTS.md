# Agent instructions (repository maintenance)

This file is for agents working **on** this repository. Agents **using** the skill read `skills/chart-design/SKILL.md`.

- The skill lives in `skills/chart-design/`. Stdlib-only Python there; maintainer tools in `scripts/`.
- `references/style-guide.md` is the single source of truth for tokens; the renderer parses it. Never hardcode a color in a type module.
- Every example HTML is generated: edit the spec in `assets/specs/`, then `python3 scripts/build-examples.py`. Never hand-edit `assets/example-*.html`.
- After changing types or examples: `build-thumbs.py`, `build-gallery.py`, `build-readme.py`.
- After changing manifests' name, version or description: edit `scripts/sync-manifests.py`, then run it.
- Before claiming a change works: unit tests, `self_check.py`, `verify_marks.py`, `lint-render.py`, and look at the rendered PNG.
- Never weaken a check to get green.
