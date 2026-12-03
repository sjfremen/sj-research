---
name: story
description: Turn a market/macro question into a finished chart story in this repo, going through explore, refine, finalise and render. Use when Sam asks a data question ("are X booming?", "what happened last time Y?"), asks for a new chart, or types /story.
---

# /story "<question>"

You are helping Sam explore a question over public data and turn the best angle into a shareable chart. Read `context/design.md`, `context/recipes.md` and the relevant `context/sources/*.md` first.

## 1. Explore (in the conversation, not in files)
- Restate the question. List the candidate series with source codes from `context/sources/`. If one is missing, check `context/sources/_backlog.md` and search (`python -m macro_insights search <source> <kw>`).
- Pull with `sources.series(...)` (cached). Quick-look with pandas: ranges, latest values, obvious transforms.
- Report 3–5 **candidate claims with numbers** ("volume +43%, the only other time was 2000"). Use the recipes: value = price × volume, group vs rest, analogue table, adjusted vs reported, "last time".
- Sanity-check: units, base periods, provisional last points, robustness to thresholds.

## 2. Refine (with Sam)
- Ask which angle to pursue, or propose the strongest one. Agree the headline claim, the subtitle (exact measure) and any rule (thresholds, windows).

## 3. Finalise
- `python -m macro_insights new <slug>` (kebab-case), then write:
  - `story.md`: question, data, findings with numbers, follow-ups.
  - `build.py`: `build(refresh) -> spec`. **Every number in the headline, labels, notes and footnote is computed**, not typed. Rules are constants at the top. Numbers taken from reports go in `facts.yaml` with a URL.
- Spec fields: see `render/charts.js` header and `stories/btc-sigma-days/build.py` (the reference implementation; `stories/_template/build.py` for an `MI.line` chart).
- For a layout `MI.line` can't do, add `stories/<slug>/chart.js` setting `window.STORY_DRAW`.

## 4. Render and look
- `python -m macro_insights build <slug>`. It prints the paths and any layout WARNs (overflow, console errors).
- **Open `output/<slug>/chart.png` with Read and check it visually:** label collisions, notes over lines, headline on one line, end labels clear of each other, footnote fits. Adjust note `pos`, y domain/ticks and wording, then rebuild until clean.

## 5. Hand over
- Show Sam the PNG path and the headline, plus the 1–2 numbers that make the claim. Suggest a one-line X post caption.
- Add follow-up questions to `story.md`. Update `context/sources/*.md` with any newly tested series or gotchas.
- Ask Sam whether it goes in the library. If yes: `python -m macro_insights feature <slug> --tags a,b [--note "…"]`. Featured stories show in the Streamlit library (`streamlit run app/main.py`); everything else stays a draft.
