"""CLI.

  python -m macro_insights build <slug> [--refresh] [--no-png]   run stories/<slug>/build.py and render
  python -m macro_insights build --all                          every story
  python -m macro_insights new <slug>                           scaffold a story folder
  python -m macro_insights list                                 stories and last render
  python -m macro_insights feature <slug> [--tags a,b] [--note "…"] [--off]   curate into the library app
  python -m macro_insights fetch <source> <code> [--refresh]    pull one series into the cache
  python -m macro_insights search <source> <keyword>            find series codes (singstat, dbnomics)
  python -m macro_insights sql "<query>"                        DuckDB over the cache (table: raw)
"""
from __future__ import annotations

import argparse
import importlib.util
import shutil
import sys
import time

from . import cache, sources
from .config import OUTPUT_DIR, STORIES_DIR
from .render import render


def _load_build(slug: str):
    path = STORIES_DIR / slug / "build.py"
    if not path.exists():
        sys.exit(f"no story at {path}")
    spec = importlib.util.spec_from_file_location(f"story_{slug.replace('-', '_')}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def cmd_build(args):
    slugs = sorted(p.name for p in STORIES_DIR.iterdir() if (p / "build.py").exists()) if args.all else [args.slug]
    for slug in slugs:
        t = time.time()
        mod = _load_build(slug)
        spec = mod.build(refresh=args.refresh)
        paths = render(slug, spec, STORIES_DIR / slug, png=not args.no_png)
        print(f"[build] {slug}: {spec['meta']['headline']} {spec['meta'].get('accent') or ''}")
        for k, p in paths.items():
            if p.exists():
                print(f"        {k:6} {p}")
        print(f"        {time.time() - t:.1f}s")


def cmd_new(args):
    dest = STORIES_DIR / args.slug
    if dest.exists():
        sys.exit(f"{dest} already exists")
    shutil.copytree(STORIES_DIR / "_template", dest)
    print(f"created {dest}: edit story.md and build.py, then: python -m macro_insights build {args.slug}")


def cmd_list(_):
    for p in sorted(STORIES_DIR.iterdir()):
        if p.name.startswith("_") or not (p / "build.py").exists():
            continue
        png = OUTPUT_DIR / p.name / "chart.png"
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(png.stat().st_mtime)) if png.exists() else "never"
        print(f"{p.name:32} last render: {when}")


def cmd_feature(args):
    from . import library
    tags = args.tags.split(",") if args.tags is not None else None
    e = library.set_entry(args.slug, featured=not args.off, tags=tags, note=args.note)
    print(f"{args.slug}: {'⭐ featured' if e['featured'] else 'draft'} tags={e['tags']}"
          + (f" note={e['note']!r}" if e.get("note") else ""))


def cmd_fetch(args):
    s = sources.series(args.source, args.code, refresh=args.refresh)
    print(f"{s.name} | {s.attrs.get('units')} | {s.index.min().date()} -> {s.index.max().date()} | n={len(s)}")
    print(s.tail(6).to_string())


def cmd_search(args):
    mod = importlib.import_module(f"macro_insights.sources.{args.source}")
    if not hasattr(mod, "search"):
        sys.exit(f"{args.source} has no search()")
    for r in mod.search(" ".join(args.keyword)):
        print(" | ".join(str(v) for v in r.values()))


def cmd_sql(args):
    import pandas as pd
    with pd.option_context("display.max_rows", 200, "display.width", 200):
        print(cache.sql(args.query))


def main():
    ap = argparse.ArgumentParser(prog="macro_insights")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("slug", nargs="?"); b.add_argument("--all", action="store_true")
    b.add_argument("--refresh", action="store_true"); b.add_argument("--no-png", action="store_true")
    b.set_defaults(fn=cmd_build)
    n = sub.add_parser("new"); n.add_argument("slug"); n.set_defaults(fn=cmd_new)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    ft = sub.add_parser("feature"); ft.add_argument("slug"); ft.add_argument("--off", action="store_true")
    ft.add_argument("--tags"); ft.add_argument("--note"); ft.set_defaults(fn=cmd_feature)
    f = sub.add_parser("fetch"); f.add_argument("source"); f.add_argument("code"); f.add_argument("--refresh", action="store_true")
    f.set_defaults(fn=cmd_fetch)
    s = sub.add_parser("search"); s.add_argument("source"); s.add_argument("keyword", nargs="+"); s.set_defaults(fn=cmd_search)
    q = sub.add_parser("sql"); q.add_argument("query"); q.set_defaults(fn=cmd_sql)
    args = ap.parse_args()
    if args.cmd == "build" and not (args.slug or args.all):
        ap.error("build needs a slug or --all")
    args.fn(args)


if __name__ == "__main__":
    main()
