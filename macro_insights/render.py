"""Render a story spec to a self-contained HTML page and a 2400x1350 PNG.

Spec = {"meta": {...}, "chart": {...}, "table": [records]}; see render/charts.js
for the chart schema and context/design.md for the editorial rules.
"""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

from .config import OUTPUT_DIR, RENDER_DIR

W, H, SCALE = 1200, 675, 2

FONTS = {
    "inter400": "inter-latin-400-normal.woff2",
    "inter500": "inter-latin-500-normal.woff2",
    "inter600": "inter-latin-600-normal.woff2",
    "inter700": "inter-latin-700-normal.woff2",
    "serif": "newsreader-latin-500-normal.woff2",
    "serifItalic": "newsreader-latin-500-italic.woff2",
    "mono400": "ibm-plex-mono-latin-400-normal.woff2",
    "mono500": "ibm-plex-mono-latin-500-normal.woff2",
}


def _font_uris() -> dict[str, str]:
    d = RENDER_DIR / "vendor" / "fonts"
    return {k: "data:font/woff2;base64," + base64.b64encode((d / f).read_bytes()).decode()
            for k, f in FONTS.items()}


KEY_RE = re.compile(r"\[\[(\w+):([^\]]+)\]\]")


def _keys(text: str) -> Markup:
    """Inline colour keys: '[[plum:today]]' -> short coloured line swatch + label (legend inside the sentence)."""
    safe = str(escape(text))
    return Markup(KEY_RE.sub(
        lambda m: f'<span class="key"><i style="background:var(--{m[1]})"></i>{m[2]}</span>', safe))


def _plain(text: str) -> str:
    return KEY_RE.sub(lambda m: m[2], text or "")


def to_html(spec: dict, static: bool, custom_js: str | None = None) -> str:
    env = Environment(loader=FileSystemLoader(RENDER_DIR / "templates"), autoescape=True)
    env.filters["keys"] = _keys
    env.filters["plain"] = _plain
    css = Environment().from_string((RENDER_DIR / "theme.css").read_text()).render(fonts=_font_uris())
    return env.get_template("chart.html").render(
        meta=spec["meta"], static=static,
        css=Markup(css),
        d3=Markup((RENDER_DIR / "vendor" / "d3.min.js").read_text()),
        charts_js=Markup((RENDER_DIR / "charts.js").read_text()),
        logo=Markup((RENDER_DIR / "brand" / "sj-logo.svg").read_text()),
        custom_js=Markup(custom_js) if custom_js else None,
        spec_json=Markup(json.dumps(spec, default=str).replace("</", "<\\/")),
    )


def screenshot(html_path: Path, png_path: Path, height: int = H) -> list[str]:
    """Render with headless Chromium. Returns layout warnings (overflow, console errors).
    height: card height in CSS px (default 675 = 16:9; a spec can ask for more via meta.height)."""
    from playwright.sync_api import sync_playwright

    warnings: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": height}, device_scale_factor=SCALE)
        page.on("console", lambda m: warnings.append(f"console.{m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: warnings.append(f"page error: {e}"))
        page.goto(html_path.resolve().as_uri())
        page.wait_for_function("window.__ready === true", timeout=15000)
        # Layout checks: content must fit the card; nothing may overflow the right/bottom edge.
        overflow = page.evaluate("""() => {
          const card = document.getElementById('card').getBoundingClientRect();
          const out = [];
          document.querySelectorAll('#card text, #card div, #card rect').forEach(n => {
            const r = n.getBoundingClientRect();
            if (r.width && (r.right > card.right + 1 || r.bottom > card.bottom + 1))
              out.push((n.textContent || n.tagName).trim().slice(0, 40));
          });
          return out;
        }""")
        warnings += [f"overflows card: {o!r}" for o in overflow[:10]]
        page.locator("#card").screenshot(path=str(png_path))
        browser.close()
    return warnings


def render(slug: str, spec: dict, story_dir: Path, png: bool = True) -> dict[str, Path]:
    out = OUTPUT_DIR / slug
    out.mkdir(parents=True, exist_ok=True)
    custom = story_dir / "chart.js"
    custom_js = custom.read_text() if custom.exists() else None

    paths = {
        "html": out / "index.html",       # interactive (site)
        "static": out / "static.html",    # PNG source
        "png": out / "chart.png",
        "json": out / "spec.json",
        "csv": out / "data.csv",
    }
    paths["html"].write_text(to_html(spec, static=False, custom_js=custom_js))
    paths["static"].write_text(to_html(spec, static=True, custom_js=custom_js))
    paths["json"].write_text(json.dumps(spec, indent=1, default=str))
    if spec.get("table") is not None:
        pd.DataFrame(spec["table"]).to_csv(paths["csv"], index=False)
    if png:
        for w in screenshot(paths["static"], paths["png"], spec["meta"].get("height", H)):
            print(f"[render] WARN {w}")
    return paths
