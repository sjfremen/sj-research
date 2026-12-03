# Macro Insights — Session Context

## What this project is
A pipeline that pulls free public market/economic data, builds original insight charts, and publishes them as **weekly** and **monthly chart packs**. Full goals, sources and phases are in [SCOPE.md](SCOPE.md).

Current phase: **0 → 1 (Foundation)**. No code yet.

## Planned file map
| Path | Purpose |
|------|---------|
| `macro_insights/sources/` | One connector per source (`fred.py`, `dbnomics.py`, `singstat.py`, `treasury.py`, `edgar.py`, `cftc.py`, ...). Each returns a tidy DataFrame |
| `macro_insights/cache.py` | Parquet cache in `data/raw/` (TTL per source), queried via DuckDB |
| `facts.yaml` | Numbers taken from reports/PDFs (value, unit, as-of, source URL, accessed date) |
| `context/sources/*.md` | One file per data source: endpoint, auth, series codes, quirks, tested example call |
| `context/recipes.md` | Analysis patterns: YoY, rolling, rebasing, value/price/volume split, weighted composites, regimes, "last time", analogue tables |
| `context/design.md` | Design tokens, layout types, editorial rules (expands the design section below) |
| `stories/<slug>/` | One story per question: `story.md`, `build.py` → `data.json`, `chart.html`, rendered `chart.png` |
| `render/` | Shared chart template, light CSS theme, JS helpers (end pills, leader-line notes, shading), Playwright PNG export |
| `.claude/skills/story/` | `/story "<question>"` skill: explore → refine → finalise → render |
| `macro_insights/series.yaml` | Series registry: id, source, source code, frequency, units, description |
| `macro_insights/transforms.py` | Pure functions: `yoy`, `mma`, `zscore`, `percentile_rank`, `rebase`, `regime_flags`, `last_time_since` |
| `macro_insights/theme/` | Design system: palette, fonts, layout template, helpers for end labels, value pills, annotations, shading |
| `packs/` | `weekly.yaml`, `monthly.yaml`: ordered lists of stories to refresh. Builder re-runs them and builds the site |
| `site/templates/` | Jinja2 templates: home, edition, chart page, archive. Light editorial CSS |
| `site/_build/` | Generated static site deployed to GitHub Pages (git-ignored; built in Actions) |
| `output/` | Rendered PNGs by pack/date (git-ignored, published via Actions) |
| `data/` | Cache (git-ignored) |
| `notebooks/` | Scratch exploration only. Anything that ships moves into `charts/` |
| `.github/workflows/` | Scheduled refresh + publish |

## Connector contract
```python
def fetch(series_code: str, start: str | None = None) -> pd.DataFrame:
    """Return columns [date, value] (date = period end, tz-naive). Raise on empty."""
```
Every connector also records `source_name`, `source_url`, and `last_updated` for footnotes.

## Chart conventions
- **Headline = the insight**, written as a claim (*"Chip volumes and prices last boomed together in 2000."*). End the headline in an italic serif accent phrase.
- **Kicker** above the headline: `REGION · TOPIC` in caps with letter spacing.
- **Subtitle** = exactly what's measured, units and transform (*"% change on a year earlier, 3-month average"*).
- **Direct labels** at the line end with latest value (`Volume +43%`). The primary series gets a filled pill. **No legends.**
- **Annotations** use thin leader lines and plain-English callouts of historical analogues.
- **Shading** marks regimes defined by an explicit rule, and the footnote states the rule.
- **Footnote** has two lines: `Source: …, date range.` then methodology/derivations.
- Canvas is 2400×1350 px (16:9 @2x). Generous margins. Y-axis unit label sits top-left of the axis.

## Design system: light editorial
Light-theme variant of the dark navy reference (Singapore chip-exports chart).

| Token | Value | Use |
|---|---|---|
| `bg` | `#F6F4EF` | Warm off-white canvas |
| `ink` | `#1E3448` | Headline, primary text |
| `muted` | `#5E7385` | Subtitle, axis labels, footnote |
| `kicker` | `#4A86B0` | Kicker text, italic accent in headline |
| `grid` | `#D6DCE1` | Dotted horizontal gridlines |
| `zero` | `#9AA8B4` | Zero line (solid, thin) |
| `series_1` | `#5B95C2` | Primary comparison series (thin, ~2px) |
| `series_2` | `#E8603C` | Hero series (thick, ~4px) + pill label |
| `series_3` | `#2E9E8A` | Third series if needed |
| `series_4` | `#B08A2E` | Fourth series if needed |
| `shade` | `#E4ECF2` | Regime shading bands |

- Fonts (to confirm): **Inter** (or Manrope) for sans text. **Instrument Serif Italic** for the headline accent. Tabular numerals on axes.
- Layout types: **line + end pills** (Singapore chips), **comparison table** with Yes/No pills and an "N of 5" score row (real yields), **stacked panels** with shared x-axis and regime bands (BTC dominance), **map backdrop** behind lines (PJM power).
- An optional "takeaway" block of 2–3 short sentences in `kicker` colour above the footnote (as in the real-yield table).
- Max 2–3 series per chart. If more are needed, split into small multiples.
- Validate palette contrast before locking it in (see the dataviz skill's validator).

## Related projects
- `../btc_strategy`: Streamlit BTC backtester. Reuse its `data_loader.py` patterns (FRED, alternative.me, Binance) for the crypto pillar.

## Chart backlog (seed ideas)
- [ ] **Hero:** Singapore IC exports, volume vs price YoY 3mma, booms shaded (recreate reference in light theme)
- [ ] Korea semis exports: value, price, volume split (first-20-days print)
- [ ] Taiwan exports to US vs China: AI server boom
- [ ] Hyperscaler capex (MSFT/GOOGL/AMZN/META) vs Asian chip exports, from EDGAR XBRL
- [ ] US net liquidity (Fed BS − TGA − RRP) vs BTC and Nasdaq
- [ ] Daily Treasury withheld tax receipts YoY as a real-time labour proxy
- [ ] Term premium (ACM) vs 10y yield decomposition
- [ ] HY spread percentile vs equity drawdowns: "how complacent is credit?"
- [ ] CFTC: asset managers' positioning extremes (Treasuries, S&P, JPY)
- [ ] Stablecoin supply growth vs BTC
- [ ] Power demand / EIA electricity data vs datacentre buildout
- [ ] Your own angle on: household power prices in data-centre grids (EIA-861M by state)
- [ ] Your own angle on: analogue tables, "which past episode does today match?" (real yields, curve, credit)
- [ ] Your own angle on: BTC dominance adjusted for stablecoins; altseason regime detection

## Ideas / next steps
- [ ] Answer the open questions in SCOPE.md §7
- [ ] Create the GitHub remote and push
- [ ] Phase 1: context layer + HTML chart template/theme + Playwright render + cache + FRED/DBnomics/SingStat connectors + `/story` skill, proven on the Singapore chip story
