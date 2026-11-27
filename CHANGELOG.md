# Changelog

## 1.0.0 — 2026-11-27

First release.

- 52 chart types across distribution, correlation, ranking, part-to-whole, evolution, hierarchy, network, flow, map and process, each with a type reference, a spec, and light, dark and full editorial examples.
- `render.py`: JSON spec → one self-contained HTML + SVG file, stdlib only.
- Honesty checks: `verify_marks.py` (lie factor from geometry, zero baselines), `verify_palette.py` (WCAG contrast per role, color-blind series separation), `self_check.py` (accessible SVG and single-file contract), `lint-render.py` (no overlapping or clipped text, real browser metrics).
- Style-guide gate with onboarding from a URL, skill, folder or pasted tokens; named profiles and `.chart-design` project markers.
- `import_data.py`: CSV, TSV, JSON and published Google Sheets → column kinds, candidate charts, starter spec.
- SVG and PNG export; gallery on GitHub Pages; manifests for Claude Code, Codex, Copilot, Factory and Qoder.
