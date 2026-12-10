# SJ Research (macro_insights): Session Context

## What this project is
Turns free public market/economic data into insight-led chart **stories** (question → claim → 2400×1350 PNG + interactive HTML). Weekly/monthly packs and a static site come later. Goals, sources and phases are in [SCOPE.md](SCOPE.md).

Current phase: **Phase 1 done** (foundation + first story). Next: Phase 1b (more layout types and connectors), then the site.

## Quick start
```bash
python3.11 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium
echo "FRED_API_KEY=<your key>" > .env            # needed for FRED
.venv/bin/python -m macro_insights build btc-sigma-days   # -> output/btc-sigma-days/chart.png
```
Library app (curated stories, no Claude inside): `.venv/bin/streamlit run app/main.py`.
Other commands: `new <slug>`, `list`, `feature <slug> --tags a,b [--note …] [--off]`, `build --all [--refresh]`, `fetch <source> <code>`, `search <source> <kw>`, `sql "<query>"`.
In Claude Code: **`/story "<question>"`** runs the explore → refine → finalise → render workflow.

## File map
| Path | Purpose |
|------|---------|
| `macro_insights/sources/` | Connectors: `singstat.py`, `fred.py`, `dbnomics.py`, `coinbase.py` (hourly OHLCV), `ssga.py` (SPDR ETF daily NAV, split-adjusted), `fiscaldata.py` (US Treasury marketable debt outstanding by class, monthly), `zillow.py` (Zillow Home Value Index by region, monthly). Contract: `fetch(code) -> (df[date, value], meta)`. Use `sources.series(source, code)` (cached) |
| `macro_insights/cache.py` | Parquet cache `data/raw/<source>/<code>.parquet` + `.meta.json`; TTL per source; stale fallback on fetch failure; `sql()` = DuckDB over all of it (table `raw`) |
| `macro_insights/assetclasses.py` | Calendar-year returns for 17 asset classes (SPDR NAV, Nasdaq-100, modelled 10y/30y Treasury TR, T-bills, 60/40, dollar, oil, housing, BTC) plus market sizes; used by `asset-class-heatmap` |
| `macro_insights/transforms.py` | `mma`, `yoy`, `rebase`, `zscore`, `pct_rank`, `episodes`, `last_time`, `distinct_extremes`, `fmt_pct`, `fmt_month` |
| `macro_insights/render.py` | Spec → self-contained HTML (fonts/D3 inlined) → Playwright PNG at 2x, with overflow/console checks |
| `macro_insights/__main__.py` | CLI |
| `render/theme.css`, `render/charts.js`, `render/templates/chart.html` | Design tokens and chart library (`MI.line` + composable `MI.frame/endLabels/notes/hover`) |
| `render/vendor/` | D3 v7.9.0, Inter and Instrument Serif Italic woff2 |
| `stories/<slug>/` | `story.md` (question, findings), `build.py` (`build(refresh) -> spec`), optional `chart.js` (custom layout) |
| `stories/_template/` | Scaffold used by `new` |
| `context/sources/*.md` | Per-source notes: auth, codes, gotchas, tested series; `_backlog.md` = sources to add |
| `context/recipes.md` | Transforms and analysis patterns |
| `context/design.md` | **Design system**: anatomy, tokens, validated palette, rules, layout types |
| `facts.yaml` | Numbers from reports/PDFs, with URL + access date |
| `library.yaml` | Curation: which stories are featured, tags, notes (edited by the app or `feature`) |
| `macro_insights/library.py` | Reads/writes `library.yaml`, lists stories with rendered metadata |
| `app/main.py` | Streamlit library: gallery of featured stories; per story Chart / Data / Method / Code tabs (curation is CLI-only: `feature`), Refresh, PNG/CSV download |
| `.claude/skills/story/SKILL.md` | `/story` workflow |
| `output/<slug>/` | `chart.png`, `index.html` (interactive), `static.html`, `spec.json`, `data.csv` (git-ignored) |
| `data/` | Cache (git-ignored) |
| *(planned)* `packs/`, `site/`, `.github/workflows/` | Pack lists, static site, scheduled publish |

## Design system: v3 "Pastel editorial"
Full spec in [context/design.md](context/design.md). Sam's brief (3 Dec 2026): a mix of Exponential View, the earlier references and Datawrapper, with its own spin. Pastel colours, simple clean titles and subtext, nothing flashy, smooth. In short:
- **Look:** warm paper `#FAF8F5`, ink `#23222B`.
- **Type:** Newsreader Medium headline at 33px (chosen to look different from Exponential View's condensed serif), plain (no italic or coloured punchline); Inter subtitle; IBM Plex Mono for the kicker, footer and small labels.
- **Labels:** colour keys as line swatches in the subtitle (`[[plum:Today]]`). One soft wash **tag** on the hero value.
- **Footer:** notes and source on the left; SJ logo + "SJ Research" (`config.BRAND`) on the right.
- **Series order:** plum `#7B5EA7`, teal `#2A9FAD`, ochre `#C9A045`, rose `#D47A9C` (validated). The old v2 names (coral/blue/amber/violet) map onto these.

## Stories
| Slug | Claim | Status |
|---|---|---|
| `btc-nasdaq-leadlag` | BTC doesn't lead the Nasdaq by a day (either way, ~0); same-day correlation rose from ~0 (2017–19) to ~0.5; BTC moves first only while stocks are closed | ✅ rendered (lines + noise band + per-year panel) |
| `asset-class-heatmap` | Returns by year for 17 asset classes, rows ordered by market size (sizes in its facts.yaml), plus a US inflation/GDP pane; 1200x1500 card | ✅ rendered (diverging heatmap) |
| `cost-of-capital-energy` | Combined index of the US 10y real rate and producer energy prices ÷ CPI (average of percentile ranks since 1958), its 12-month change, and each component; four stacked panels via story `chart.js` composing `MI.frame` (`marginLeft` aligns them); 1200x1800 card | ✅ rendered (stacked lines) |
| `btc-sigma-days` | Every day in σ of prior 90-day vol: 40 three-sigma down days since 2016 (normal: 5); 90 days later median +21.6% vs +9.4% any day; latest day an ochre dot (intraday when live) | ✅ rendered (σ dot scatter + side panel) |

## Related projects
- `../btc_strategy`: Streamlit BTC backtester. Reuse its `data_loader.py` patterns (alternative.me, Binance) for the crypto pillar.

## Story backlog
- [ ] Korea semis exports: value, price, volume split (first-20-days print)
- [ ] Taiwan exports to US vs China: AI server boom
- [ ] Hyperscaler capex (MSFT/GOOGL/AMZN/META) vs Asian chip exports (EDGAR XBRL)
- [ ] US net liquidity (Fed BS − TGA − RRP) vs BTC and Nasdaq (indexed, one axis)
- [ ] Daily Treasury withheld tax receipts YoY as a real-time labour proxy
- [ ] Term premium (ACM) vs 10y yield decomposition
- [ ] HY spread percentile vs equity drawdowns: "how complacent is credit?"
- [ ] CFTC: asset managers' positioning extremes (Treasuries, S&P, JPY)
- [ ] Household power prices in data-centre grids (EIA-861M by state) → map-backdrop layout
- [ ] Analogue table: "which past episode does today match?" → table layout
- [ ] BTC dominance adjusted for stablecoins; altseason regimes → stacked-panel layout

## Next steps
- [ ] Add `FRED_API_KEY` to `.env`
- [ ] Create the GitHub remote and push
- [ ] Phase 1b: table, stacked-panel and map layouts; EIA, Treasury, DefiLlama/CoinGecko connectors
- [ ] Phase 2/3: `packs/` + static site + GitHub Actions publish

## Workflow decision (3 Dec 2026)
Questions are asked in Claude Code (terminal/VS Code, on Sam's plan) with `/story`. The Streamlit app is a **curated library only**, with no Claude/API calls (an Agent SDK 'Ask' tab would be API-billed). Sam features the best stories.
