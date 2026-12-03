# SJ Research

Curated market analysis by [@samjrule](https://x.com/samjrule). (Code package: `macro_insights`.)

Weekly and monthly chart packs of original market and macro insights, built from free public data.

- **Scope & plan:** [SCOPE.md](SCOPE.md)
- **Working context, conventions & design system:** [CONTEXT.md](CONTEXT.md)

Status: Phase 1 (foundation) built. First story: [`stories/btc-sigma-days`](stories/btc-sigma-days/story.md).

```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
.venv/bin/python -m macro_insights build btc-sigma-days   # -> output/btc-sigma-days/chart.png
```

Browse the curated library:
```bash
.venv/bin/streamlit run app/main.py
```
