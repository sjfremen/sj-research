"""SJ Research library: browse, refresh and download curated stories.

Run:  .venv/bin/streamlit run app/main.py
No Claude calls in here; new stories are made in the terminal with /story.
Owner mode (refresh buttons, drafts, hints) is on when a local .env exists or SJ_OWNER=1;
the hosted copy has neither, so visitors see a clean portfolio of featured stories.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OWNER = os.getenv("SJ_OWNER", "1" if (ROOT / ".env").exists() else "0") == "1"

from macro_insights import library  # noqa: E402

st.set_page_config(page_title="SJ Research", page_icon="📈", layout="wide")
LOGO = (ROOT / "render" / "brand" / "sj-logo.svg").read_text()
X_URL = "https://x.com/samjrule"
st.markdown("""
<style>
  .block-container { padding-top: 2rem; max-width: 1320px; }
  .mi-kicker { font-family: ui-monospace, Menlo, monospace; font-size: 0.7rem; font-weight: 500; letter-spacing: .07em; text-transform: uppercase; color: #6A4F96; }
  .mi-headline { font-family: "Iowan Old Style", Georgia, serif; font-size: 1.3rem; font-weight: 400; color: #23222B; line-height: 1.2; margin: .2rem 0 .25rem; }
  .mi-accent { font-style: normal; color: inherit; }
  .mi-meta { font-family: ui-monospace, Menlo, monospace; font-size: 0.72rem; color: #77748A; }
  .mi-brand { display:flex; align-items:center; gap:10px; margin: .2rem 0 .8rem; }
  .mi-brand svg { width: 38px; height: 38px; flex: none; }
  .mi-brand-name { font-family: "Iowan Old Style", Georgia, serif; font-size: 1.25rem; font-weight: 500; color: #23222B; line-height: 1.1; }
  .mi-brand-tag { font-size: .78rem; color: #77748A; }
  .mi-brand-tag a { color: #6A4F96; text-decoration: none; font-weight: 500; }
  .mi-tag { display:inline-block; font-size: .7rem; background: rgba(123,94,167,.14); color:#4A3A6B; border-radius: 6px; padding: 1px 7px; margin-right: 4px; }
</style>""", unsafe_allow_html=True)


# Charts are drawn on a 1200px-wide card (675px tall unless the spec sets meta.height); scale it down to the
# panel width (hover still works). Frame height = card height x the typical scale.
CHART_SCALE = 565 / 675
FIT_SCRIPT = """<script>
(function () {
  function fit() {
    const card = document.getElementById("card");
    if (!card) return;
    const s = Math.min(1, window.innerWidth / 1200);
    card.style.transformOrigin = "0 0";
    card.style.transform = "scale(" + s + ")";
    document.documentElement.style.overflow = "hidden";
  }
  window.addEventListener("resize", fit);
  fit();
})();
</script>"""


def headline_html(meta: dict, slug: str) -> str:
    kicker = " · ".join(meta.get("kicker", [])) or slug
    h = meta.get("headline", "(not rendered yet)")
    a = meta.get("accent") or ""
    return (f'<div class="mi-kicker">{kicker}</div>'
            f'<div class="mi-headline">{h} <span class="mi-accent">{a}</span></div>')


def tags_html(tags: list[str]) -> str:
    return "".join(f'<span class="mi-tag">{t}</span>' for t in tags)


def refresh(slug: str) -> None:
    with st.status(f"Refreshing {slug}…", expanded=False) as s:
        r = subprocess.run([sys.executable, "-m", "macro_insights", "build", slug, "--refresh"],
                           cwd=ROOT, capture_output=True, text=True)
        st.code((r.stdout + r.stderr)[-3000:] or "(no output)")
        s.update(label=f"{'Refreshed' if r.returncode == 0 else 'Refresh failed'}: {slug}",
                 state="complete" if r.returncode == 0 else "error")


def open_story(slug: str | None) -> None:
    if slug:
        st.query_params["story"] = slug
    else:
        st.query_params.clear()


# ── Sidebar: filters ──────────────────────────────────────────────────────────
all_stories = library.stories()
all_tags = sorted({t for s in all_stories for t in s["tags"]})

with st.sidebar:
    st.markdown(
        f'<div class="mi-brand">{LOGO}<div><div class="mi-brand-name">SJ Research</div>'
        f'<div class="mi-brand-tag">Curated market analysis by <a href="{X_URL}" target="_blank">@samjrule</a></div></div></div>',
        unsafe_allow_html=True)
    if OWNER:
        st.caption("Make new stories in the terminal with `/story`.")
    show_all = OWNER and st.toggle("Show drafts too", value=False)
    tag_filter = st.multiselect("Tags", all_tags)
    query = st.text_input("Search", placeholder="headline, slug, note…")
    if OWNER:
        st.divider()
        if st.button("↻ Refresh all featured", use_container_width=True):
            for s in all_stories:
                if s["featured"]:
                    refresh(s["slug"])
            st.rerun()
        st.caption(f"{sum(s['featured'] for s in all_stories)} featured · {len(all_stories)} total")

selected = st.query_params.get("story")

# ── Detail view ───────────────────────────────────────────────────────────────
story = next((s for s in all_stories if s["slug"] == selected), None)
if story:
    if st.button("← Library"):
        open_story(None)
        st.rerun()

    meta = story["meta"]
    head, actions = st.columns([3, 1.2], vertical_alignment="bottom")
    with head:
        st.markdown(headline_html(meta, story["slug"]), unsafe_allow_html=True)
        when = story["rendered_at"].strftime("%-d %b %Y %H:%M") if story["rendered_at"] else "never"
        st.markdown(f'<div class="mi-meta">Last rendered {when} · {tags_html(story["tags"])}</div>',
                    unsafe_allow_html=True)
    with actions:
        a1, a2 = st.columns(2)
        if OWNER and a1.button("↻ Refresh data", use_container_width=True):
            refresh(story["slug"])
            st.rerun()
        if story["png"]:
            a2.download_button("⬇ PNG", story["png"].read_bytes(), file_name=f"{story['slug']}.png",
                               mime="image/png", use_container_width=True)

    t_chart, t_data, t_method, t_code = st.tabs(["Chart", "Data", "Method", "Code"])

    with t_chart:
        html = library.read(story["out"] / "index.html")
        if html:
            card_h = meta.get("height", 675)
            components.html(html.replace("</body>", FIT_SCRIPT + "</body>"), height=int(card_h * CHART_SCALE), scrolling=False)
            st.caption("Interactive version: hover for values. The PNG download is the 2400×1350 export for X.")
        else:
            st.info(f"Not rendered yet: `python -m macro_insights build {story['slug']}`")

    with t_data:
        csv = story["out"] / "data.csv"
        if csv.exists():
            df = pd.read_csv(csv).iloc[::-1]  # newest first
            st.caption(f"{len(df):,} rows · newest first")
            st.dataframe(df, use_container_width=True, height=460, hide_index=True)
            st.download_button("⬇ data.csv", csv.read_bytes(), file_name=f"{story['slug']}.csv", mime="text/csv")
        else:
            st.info("No data table for this story yet.")

    with t_method:
        left, right = st.columns([1.4, 1])
        with left:
            st.markdown(re.sub(r"^(#+) ", lambda m: "#" * min(len(m[1]) + 3, 6) + " ",
                               library.read(story["dir"] / "story.md") or "_No story.md_", flags=re.M))
        with right:
            if meta.get("notes"):
                st.markdown("**Rules & notes (as printed on the chart)**")
                for n in meta["notes"]:
                    st.markdown(f"- {n}")
            if meta.get("source"):
                st.markdown(f"**Source:** {meta['source']}")
            if meta.get("facts"):
                st.markdown("**Computed facts (latest build)**")
                st.json(meta["facts"], expanded=1)

    with t_code:
        st.caption("Every number on the chart is computed here, so a refresh keeps it true.")
        st.code(library.read(story["dir"] / "build.py"), language="python")
        if (story["dir"] / "chart.js").exists():
            with st.expander("chart.js (custom layout)"):
                st.code(library.read(story["dir"] / "chart.js"), language="javascript")

    st.stop()

# ── Gallery ───────────────────────────────────────────────────────────────────
def matches(s: dict) -> bool:
    if not show_all and not s["featured"]:
        return False
    if tag_filter and not set(tag_filter) & set(s["tags"]):
        return False
    if query:
        hay = " ".join([s["slug"], s["note"], s["meta"].get("headline", ""), s["meta"].get("accent") or "",
                        " ".join(s["meta"].get("kicker", []))]).lower()
        return query.lower() in hay
    return True


shown = sorted((s for s in all_stories if matches(s)),
               key=lambda s: (s["featured"], s["rendered_at"] or 0), reverse=True)

st.markdown("## Library")
if not shown:
    st.info("Nothing here yet. Feature a story with `python -m macro_insights feature <slug>`, "
            "or switch on **Show drafts too**.")

cols = st.columns(2, gap="large")
for i, s in enumerate(shown):
    with cols[i % 2]:
        with st.container(border=True):
            if s["png"]:
                st.image(str(s["png"]), use_container_width=True)
            st.markdown(headline_html(s["meta"], s["slug"]), unsafe_allow_html=True)
            when = s["rendered_at"].strftime("%-d %b %Y") if s["rendered_at"] else "not rendered"
            draft = "" if s["featured"] else "draft · "
            st.markdown(f'<div class="mi-meta">{draft}{when} · {tags_html(s["tags"])}</div>',
                        unsafe_allow_html=True)
            if s["note"]:
                st.caption(s["note"])
            if st.button("Open", key=f"open-{s['slug']}", use_container_width=True):
                open_story(s["slug"])
                st.rerun()
