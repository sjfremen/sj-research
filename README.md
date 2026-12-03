# Macro Insights

Weekly and monthly chart packs of original market and macro insights, built from free public data.

- **Scope & plan:** [SCOPE.md](SCOPE.md)
- **Working context, conventions & design system:** [CONTEXT.md](CONTEXT.md)

Status: Phase 1 (foundation) built. First story: [`stories/sg-chip-exports`](stories/sg-chip-exports/story.md).

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
.venv/bin/python -m macro_insights build sg-chip-exports   # -> output/sg-chip-exports/chart.png
```

Browse the curated library:
```bash
.venv/bin/streamlit run app/main.py
```
