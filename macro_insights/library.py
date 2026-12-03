"""The curated library: which stories Sam has picked as the best ones.

library.yaml (committed) looks like:

  stories:
    btc-sigma-days:
      featured: true
      tags: [crypto, bitcoin]
      added: 2026-12-03
      note: "Posted on X 3 Dec"

Stories not listed are drafts. Rendered output lives in output/<slug>/.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import yaml

from .config import OUTPUT_DIR, ROOT, STORIES_DIR

LIBRARY_FILE = ROOT / "library.yaml"


def load() -> dict:
    if not LIBRARY_FILE.exists():
        return {}
    return (yaml.safe_load(LIBRARY_FILE.read_text()) or {}).get("stories", {}) or {}


def save(entries: dict) -> None:
    header = "# Curated stories. Edit here, in the app, or with `python -m macro_insights feature <slug>`.\n"
    LIBRARY_FILE.write_text(header + yaml.safe_dump({"stories": entries}, sort_keys=True, allow_unicode=True))


def set_entry(slug: str, featured: bool | None = None, tags: list[str] | None = None,
              note: str | None = None) -> dict:
    if not (STORIES_DIR / slug / "build.py").exists():
        raise ValueError(f"no story named {slug!r}")
    entries = load()
    e = entries.setdefault(slug, {"featured": False, "tags": [], "added": dt.date.today().isoformat()})
    if featured is not None:
        e["featured"] = featured
    if tags is not None:
        e["tags"] = sorted({t.strip().lower() for t in tags if t.strip()})
    if note is not None:
        e["note"] = note
    save(entries)
    return e


def stories() -> list[dict]:
    """Every story folder with its curation entry and rendered metadata (if any)."""
    entries = load()
    out = []
    for d in sorted(p for p in STORIES_DIR.iterdir() if p.is_dir() and not p.name.startswith("_")):
        if not (d / "build.py").exists():
            continue
        o = OUTPUT_DIR / d.name
        spec = json.loads((o / "spec.json").read_text()) if (o / "spec.json").exists() else {}
        png = o / "chart.png"
        entry = entries.get(d.name, {})
        out.append({
            "slug": d.name,
            "dir": d,
            "out": o,
            "meta": spec.get("meta", {}),
            "png": png if png.exists() else None,
            "rendered_at": dt.datetime.fromtimestamp(png.stat().st_mtime) if png.exists() else None,
            "featured": bool(entry.get("featured")),
            "tags": entry.get("tags", []),
            "added": str(entry.get("added", "")),
            "note": entry.get("note", ""),
        })
    return out


def read(path: Path) -> str:
    return path.read_text() if path.exists() else ""
