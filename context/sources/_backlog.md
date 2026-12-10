# Sources not yet wired up

Add a connector in `macro_insights/sources/<name>.py` (same `fetch(code) -> (df, meta)` contract), register it in `SOURCES`, then write `context/sources/<name>.md` with tested series.

| Source | Endpoint | Auth | For |
|---|---|---|---|
| US Treasury Fiscal Data | `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/` | none | Daily Treasury Statement: TGA, withheld taxes, auctions |
| NY Fed Markets | `https://markets.newyorkfed.org/api/` | none | SOFR, repo, reference rates |
| NY Fed ACM term premium | CSV/XLS on newyorkfed.org | none | 10y term premium |
| Fed GSW TIPS curve | `https://www.federalreserve.gov/data/tips-yield-curve-and-inflation-compensation.htm` (CSV) | none | 2y real yield history (lags ~weeks) |
| EIA | `https://api.eia.gov/v2/` (e.g. `electricity/retail-sales`) | free key | Power prices by state (EIA-861M), generation, oil |
| SEC EDGAR XBRL | `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` | none; User-Agent with contact required | Capex, revenue (hyperscalers, semis) |
| CFTC COT | Socrata `https://publicreporting.cftc.gov/resource/` | none | Futures positioning |
| Korea trade | KITA / customs (UNIPASS) / KOSIS | key for KOSIS | Semis exports, first-20-days print |
| Taiwan MOF | Trade statistics portal (CSV) | none | Exports by product and destination |
| ~~Coinbase Exchange~~ | ✅ wired: see `coinbase.md` | | |
| CoinGecko | `https://api.coingecko.com/api/v3/` | free demo key | Coin prices, market caps |
| DefiLlama | `https://stablecoins.llama.fi/` | none | Stablecoin supply history |
| CoinMarketCap | global-metrics historical | paid tier for history | Total cap, BTC dominance |
| Binance | `https://fapi.binance.com/` | none | Funding rates (see ../btc_strategy) |
| US Treasury Fiscal Data | `fiscaldata` connector, MSPD table 1 | none | Marketable debt by class (Bills, Notes, Bonds, TIPS, FRN). Note: total row's security_type_desc isn't "Marketable", so sum the classes |
| Zillow Research | `zillow` connector, ZHVI metro CSV | none | Typical home value, smoothed SA; "United States" row is national. ~1 month lag (Case-Shiller ~2). Redfin's S3 market tracker returned 403 (not used) |
