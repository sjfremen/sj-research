# Macro Insights — Project Scope

> Status: **Planning (v0.1, Dec 2026)**. This is the living scope doc. Decisions get logged at the bottom.

## 1. Goal

Build a repeatable pipeline that turns **free, public market and economic data** into **original, high-level insight charts**. They go out as polished **chart packs** every **week** and every **month**.

The value is in the angle, not the data. Each chart should make one claim that most people haven't seen. Examples: *"Chip volumes and prices last boomed together in 2000"*, or deriving export **volume** by dividing value by an export price index.

### What "good" looks like
- Each chart has a **headline that states the insight** and a subtitle that says exactly what is measured.
- Each chart can stand alone on X / LinkedIn as a single image.
- A pack can be refreshed with **one command** (and eventually with no command, on a schedule).
- Methodology is reproducible: the source series, transform, and date range are in the footnote and in code.

### Non-goals (for now)
- Trading signals or backtests (that's `btc_strategy`).
- Real-time / intraday data.
- Paid data (Bloomberg, Refinitiv, S&P PMIs). If an insight needs it, find a public proxy or drop it.

## 2. Audience & outputs

| Output | Cadence | Contents | Format |
|---|---|---|---|
| **Weekly Pack** | Every weekend (data through Fri close) | 8–10 charts: liquidity, rates, credit, positioning, crypto, plus any high-frequency release from that week | PNGs (16:9, 2400×1350) + one HTML page |
| **Monthly Pack** | ~mid-month, after Asian trade data and US CPI/jobs | 12–15 charts: trade/semis trackers, inflation, labour, global cycle, plus a **Chart of the Month** deep dive | PNGs + HTML page (+ optional PDF) |
| **Deep dives** | Ad hoc | 1 thesis, 3–6 charts (like the Singapore chip boom piece) | PNG thread + HTML |
| **Explorer** (later) | Always on | Browse every series/chart, change date ranges | Streamlit or static site |

Primary audience: Sam's X followers and Sam. They're market-literate, so skip textbook explanations and lead with the "so what".

## 3. Content pillars (draft: confirm/reorder)

1. **AI & semiconductor cycle**: Asian export trackers (Korea, Taiwan, Singapore, Japan). Value vs price vs volume. Memory vs logic. Hyperscaler capex from SEC XBRL filings.
2. **Liquidity & rates**: Fed balance sheet, TGA, RRP, "net liquidity", reserves, curve shape, real yields, term premium, SOFR stress.
3. **Credit & risk appetite**: HY/IG spreads, financial conditions, equity breadth, vol.
4. **US macro pulse**: claims, payrolls revisions, inflation components, GDPNow, Treasury tax receipts (a real-time economy proxy).
5. **Global trade & China**: customs data, commodity flows, FX, China credit.
6. **Crypto**: BTC vs liquidity, ETF flows, stablecoin supply, funding/basis. Shares data loaders with `btc_strategy`.
7. **Positioning**: CFTC Commitments of Traders, fund flows.

## 4. Candidate data sources (all free/public)

| Source | Access | Covers | Notes |
|---|---|---|---|
| **FRED** (St. Louis Fed) | REST API, free key | Rates, spreads, Fed balance sheet, macro | Backbone. `fredapi` or raw requests |
| **DBnomics** | REST API, no key | Aggregates IMF, OECD, ECB, BIS, Eurostat, national stats | Best single source for global series |
| **US Treasury Fiscal Data** | REST API, no key | Daily Treasury Statement (TGA, tax receipts), debt, auctions | Daily, very timely |
| **NY Fed Markets API** | REST, no key | SOFR, repo, ACM term premium, primary dealer stats | |
| **SingStat Table Builder** | REST API | Singapore trade, export price indices | Used in the reference chart |
| **Korea (KITA / customs)** | Web / KOSIS API | First-20-days exports (earliest global trade print) | Semis bellwether. Access needs testing |
| **Taiwan MOF / DGBAS** | Web/CSV | Exports by product, export orders | |
| **Japan e-Stat / MOF** | API (key) | Trade by commodity | |
| **China GACC / NBS** | Web (messy) | Trade, activity | Possibly via DBnomics/IMF instead |
| **SEC EDGAR XBRL** | REST, no key (User-Agent required) | Company capex, revenue (hyperscalers, semis) | `companyfacts` endpoint |
| **CFTC COT** | CSV / Socrata API | Futures positioning | Weekly, Fri release |
| **BLS / BEA** | REST APIs (key) | CPI detail, jobs, GDP | FRED mirrors most of it |
| **EIA** | REST (key) | Oil, gas, power demand (AI datacentre angle) | |
| **ECB Data Portal / BIS** | SDMX REST | Euro rates, credit, global liquidity | |
| **Prices** | yfinance / Stooq | Equities, ETFs, FX, commodities | Unofficial, so wrap with caching and fallbacks |
| **Crypto** | CoinGecko, DefiLlama, Binance, mempool.space | Prices, stablecoins, funding, on-chain | Reuse `btc_strategy/data_loader.py` patterns |

Every source goes through a single connector interface (see CONTEXT.md). Each connector gets an access test in Phase 1.

## 5. Recommended approach

**Python data pipeline → static chart packs, with Streamlit as an optional explorer later.**

Streamlit is good for exploring, but it's a weak fit for *publishing* weekly packs. Packs need fixed, pixel-perfect images and a shareable page that doesn't need a running server. Proposed design:

```
fetch (connectors, cached parquet)
  → transform (yoy, 3mma, z-scores, regime flags)
    → chart specs (one function per chart: data → figure + headline + annotations)
      → render (PNG 2400×1350 + interactive HTML)
        → pack builder (weekly.yaml / monthly.yaml → site page)
          → GitHub Actions cron → GitHub Pages
```

- **Core workflow: question → story → shareable visual.** The unit of work is a *story*, not a dashboard series:
  1. *Explore*: ask a question; the agent pulls and caches data and shows quick plain charts plus the key numbers.
  2. *Refine*: sharpen the question, find the angle ("last time this happened", adjusted vs reported, group A vs B), and write rule-based definitions.
  3. *Finalise*: create `stories/<slug>/` with `story.md` (question, findings, sources), `build.py` (fetch + compute → `data.json`) and `chart.html` (the visual).
  4. *Render*: one command turns the chart into a 2400×1350 PNG for X; the same HTML embeds interactively on the site.
  5. *Refresh*: any story re-runs on new data. Weekly/monthly packs are lists of stories to refresh.
- **Charting engine (decided): HTML/SVG** (D3 or Observable Plot) with one shared CSS theme, saved to PNG with Playwright. Plotly was dropped: it can't do the reference layouts (tables with pills, map overlays, stacked panels, mixed sans/serif-italic headlines). Python computes the data; the browser draws.
- **Storage (decided): no database server.** Parquet cache per series plus metadata, queried with DuckDB (a library, so no server). Plus `facts.yaml` for numbers taken from reports or PDFs, each with source URL and access date. Revisit only for tick data, multiple writers or tracking how data gets revised.
- **Context layer:** what makes spinning up new questions fast. It's written instructions the agent reads every session:
  - `context/sources/*.md`: one file per source: endpoint, auth, series codes, quirks, and a tested example call
  - `context/recipes.md`: standard transforms and analysis patterns: YoY, rolling, rebasing, value = price × volume, weighted group composites, episode/regime detection, "last time", analogue comparison tables
  - `context/design.md`: tokens, chart types (line + end pills, comparison table, stacked panels, map backdrop) and editorial rules
  - A Claude Code skill (`/story "<question>"`) that walks through the workflow above.
- **Site (decided):** a public **static site**, generated with Jinja2 and hosted on GitHub Pages (Cloudflare Pages or Vercel as fallbacks). It loads instantly, has no server to sleep or crash, and gives each page its own preview image for X. Charts are embedded Plotly, so they keep hover, zoom and toggles. Site map:
  - `/`: latest weekly pack
  - `/weekly/YYYY-MM-DD/` and `/monthly/YYYY-MM/`: fixed editions, each with its own preview image
  - `/charts/<slug>/`: an evergreen page per chart (always the latest version) plus a methods note
  - `/archive/` and `/feed.xml` (RSS)
  - Streamlit, if ever needed, is a separate explorer linked from the site, never the front door.
- **Automation:** GitHub Actions on a schedule. Secrets (FRED key etc.) live in repo secrets.
- **Insight layer:** each chart spec computes its own "what changed" facts (latest value, percentile vs history, last time this happened). These drive a draft headline that Sam edits. This is the part that makes it more than a dashboard.

## 6. Phases

| Phase | Deliverable | Done when |
|---|---|---|
| **0. Setup** | Repo, SCOPE, CONTEXT | ✅ this commit |
| **1. Foundation** ✅ | Context layer (`context/`); HTML chart template + light CSS theme + Playwright render; parquet/DuckDB cache; connectors for FRED, DBnomics, SingStat; `/story` skill; **first story** recreating the Singapore chip chart in the light theme | One question goes from explore to PNG to site page via the skill |
| **1b. Story types** | Remaining layout templates: comparison table (real-yield style), stacked panels (stablecoin style), map backdrop (power bills style); EIA, CoinGecko/DefiLlama and Treasury connectors | Each layout used by one real story |
| **2. Weekly Pack v1** | 8 charts across pillars 2, 3, 6, 7; pack builder; PNG + HTML output | `python -m macro_insights build weekly` produces a full pack |
| **3. Automation** | GitHub Actions cron; data-freshness checks; GitHub Pages deploy; "what moved this week" summary | Pack publishes without manual steps |
| **4. Monthly Pack** | Trade/semis trackers (Korea, Taiwan, Singapore, Japan), inflation, labour; Chart of the Month template | First monthly pack published |
| **5. Explorer & distribution** | Streamlit (or static) series explorer; auto-drafted X thread text per pack | Optional |

## 7. Open questions (for Sam)

1. **Pillars:** which 3 matter most for v1? (Draft guess: AI/semis, liquidity/rates, crypto.)
2. ~~**Publishing:**~~ ✅ Public static site (see §5 and decision log).
3. **Repo visibility:** public repo (good for portfolio/credibility) or private?
4. **Branding:** handle/watermark on every chart (e.g. `@samjrule`)? Fonts: OK to use free Google Fonts (Inter / Instrument Serif)?
5. **Day/time** for the weekly pack (e.g. Saturday morning)?
6. **Existing charts:** list or export of past X charts to seed the chart backlog (I couldn't read the X feed from here).

## 8. Decision log

| Date | Decision |
|---|---|
| 2026-12-03 | Project created. Static chart packs as primary output; Streamlit optional. Light-theme variant of editorial reference style. |
| 2026-12-03 | **Public static site** chosen over Streamlit as the shareable front end. Reasons: instant load (no cold starts), per-page preview images for X, fixed archive URLs, free hosting. Rebuilt by a GitHub Actions cron. |
| 2026-12-03 | Workflow is **question → story → visual** (explore and refine first, then share). Charts drawn in **HTML/SVG + Playwright PNG**, not Plotly. **No database server**: parquet + DuckDB + `facts.yaml`. A context layer plus a `/story` skill is a Phase 1 deliverable. Based on reviewing the reference charts (power bills/PJM, real-yield analogue table, BTC dominance ex-stablecoins). |
| 2026-12-03 | **Design v3 "Pastel editorial"** replaces v2. Mix of Exponential View (serif + mono pairing, washes), the earlier references (claim headline, one highlight) and Datawrapper (restraint). Pastel plum/teal/ochre/rose palette, validated. Spec: `context/design.md`. |
| 2026-12-03 | Brand: charts are credited **SJ Research** with a small SJ monogram (pastel plum square, teal bar) instead of @samjrule. Name lives in `config.BRAND`, logo in `render/brand/sj-logo.svg`. |
| 2026-12-03 | Headlines are plain: no italic or coloured accent phrase. `meta.accent` still exists but renders like the rest of the headline. |
| 2026-12-03 | Removed the `sg-chip-exports` story (Sam: not needed). SingStat connector and notes kept. |
| 2026-12-03 | Brand name for the app and repo docs is **SJ Research**, "Curated market analysis by @samjrule" (links to x.com/samjrule). Python package stays `macro_insights`. Added `btc-crash-days-vol` alongside the original so both can be compared. |
| 2026-12-03 | Added `btc-sigma-days` (daily returns in σ, fat tails vs normal) as a third BTC view. Tags now have an opaque background so they sit cleanly over dense dots. |
| 2026-12-03 | Dropped `btc-crash-days-vol` (Sam prefers `btc-sigma-days`). `btc-sigma-days` gains a forward-returns panel (7/30/90d median after −3σ vs any day), a plain headline and a dated tag. `MI.frame` accepts `chart.marginRight` for side panels. |
| 2026-12-03 | Removed `btc-crash-days` (raw 10% drops); `btc-sigma-days` is the BTC story and the new reference implementation. Its latest day is an ochre dot keyed in the subtitle ("intraday" while live), with a bare σ/% label; normal-distribution counts dropped from the footnote. |
| 2026-12-03 | App is Sam's archive and a public-facing portfolio: removed the Curate tab. Featuring, tags and notes are set with `python -m macro_insights feature` or in library.yaml. |
| 2026-12-03 | Hosting: Streamlit Community Cloud from GitHub. Rendered `output/<slug>/` is committed (only `output/_template/` ignored) so the hosted app shows charts without Playwright or the data cache; update = rebuild locally, commit, push. App owner mode (refresh, drafts, hints) only when a local `.env` exists or `SJ_OWNER=1`. Requirements pinned to the tested versions. |
| 2026-12-07 | Cross-asset returns: SPDR NAV files (State Street, free, no key) for stocks/REITs/gold, price return only (no free distribution history found); bonds can't come from NAV and FRED's ICE total-return indexes only go back to Dec 2023, so the 10y Treasury is modelled from DGS10. Excluded: iShares (serves a web page, not the file), Farside and ICI (bot walls), Yahoo/Stooq. |
| 2026-12-07 | Asset-class heatmap rows ordered by market size. Sizes: published anchors (facts.yaml) rolled forward by price; Treasuries/T-bills live from US Treasury MSPD; BTC = schedule supply x price; housing = Fed Z.1 owner-occupied real estate rolled forward by Case-Shiller. Lagged monthly series (housing) keep their own end date, marked †, instead of pulling the common cut-off back. |
| 2026-12-07 | Dropped the quilt; the heatmap is the cross-asset view. Added 60/40, 30y Treasury (modelled), dollar (FRED broad), China (GXC), oil (WTI) and a US inflation/GDP pane. Taller cards via optional `meta.height` (heatmap: 1200x1500, 4:5). FRED errors now redact the API key (requests puts the full URL in HTTPError). |
| 2026-12-10 | Heatmap: removed US REITs. Fund rows are price-only, and REITs' ~4% yield made the row the most misleading (+1.9%/yr shown vs roughly +6% total). Other stock rows stay price-only and footnoted; S&P gap ~1.8%/yr (Damodaran). The dollar index (weekly) is treated as lagged so it no longer holds back the cut-off; † only marks series ending before it. |
| 2026-12-10 | Heatmap housing row: Zillow ZHVI (national, SA) instead of Case-Shiller SA; a month fresher (Oct vs Sep). Same-home indexes (Zillow, Case-Shiller, FHFA) all showed +0.7–1.2% YTD; median-price series (Realtor.com list, Census new homes) are mix-driven and not used. |
| 2026-12-10 | Cost of capital and energy: real 10y (GS10 minus core CPI y/y) and PPIENG ÷ CPI, combined as the average of percentile ranks (equal weights). CPI kept over PCE (tested: same conclusion) for familiarity. No published index combines the two (FCIs omit energy or use nominal rates; BLS KLEMS input prices are annual and lagged). Heatmap: inflation y/y now matched by date (CPI Oct 2025 missing made the Oct 2026 figure a 13-month change); small-cap row relabelled (SPSM tracked the Russell 2000 until Oct 2017). |
