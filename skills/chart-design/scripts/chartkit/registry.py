"""Discovers chart types: every module in chartkit/types/ with META + render(ctx)."""
from __future__ import annotations

import importlib
import pkgutil

from . import types as _types_pkg

REQUIRED_META = ("slug", "name", "family", "encoding", "best_for", "read", "why", "watch")
FAMILIES = (
    "distribution", "correlation", "ranking", "part-to-whole", "evolution",
    "flow", "hierarchy", "network", "map", "process",
)


def load_types() -> dict:
    found = {}
    for mod_info in pkgutil.iter_modules(_types_pkg.__path__):
        if mod_info.name.startswith("_"):
            continue
        mod = importlib.import_module(f"{_types_pkg.__name__}.{mod_info.name}")
        meta = getattr(mod, "META", None)
        if meta is None or not callable(getattr(mod, "render", None)):
            raise ImportError(f"chartkit.types.{mod_info.name}: needs META dict and render(ctx)")
        missing = [k for k in REQUIRED_META if k not in meta]
        if missing:
            raise ImportError(f"chartkit.types.{mod_info.name}: META missing {', '.join(missing)}")
        if meta["family"] not in FAMILIES:
            raise ImportError(f"chartkit.types.{mod_info.name}: family {meta['family']!r} not in {FAMILIES}")
        if meta["slug"] in found:
            raise ImportError(f"duplicate chart slug {meta['slug']!r}")
        found[meta["slug"]] = mod
    return found
