# FRED (St. Louis Fed)

- **Connector:** `sources.get("fred", "<SERIES_ID>")`
- **Auth:** `FRED_API_KEY` in `.env` (free key: https://fred.stlouisfed.org/docs/api/api_key.html). **Required in practice**: the keyless `fredgraph.csv` fallback hangs for scripted clients (tested Dec 2026).
- **Discovery:** search on fred.stlouisfed.org; the series id is in the URL.
- Missing values are `"."`; the connector drops them. Dates are period start (FRED convention). Use `.resample("ME").last()` etc. to align with month-end sources.

## Go-to series
| Theme | IDs |
|---|---|
| Rates | `DGS2`, `DGS10`, `DGS30`, `T10Y2Y`, `T10Y3M`, `DFF`, `SOFR` |
| Real yields / breakevens | `DFII5`, `DFII10`, `T5YIE`, `T10YIE`, `T5YIFR` |
| Fed balance sheet / liquidity | `WALCL` (total assets), `WTREGEN` (TGA), `RRPONTSYD` (ON RRP), `WRESBAL` (reserves) |
| Credit | `BAMLH0A0HYM2` (HY OAS), `BAMLC0A0CM` (IG OAS), `BAA10Y` (Baa minus 10y) |
| Conditions | `NFCI`, `STLFSI4` |
| Macro | `ICSA` (claims), `PAYEMS`, `UNRATE`, `CPIAUCSL`, `CPILFESL`, `PCEPILFE` |
| Commodities / FX | `DCOILWTICO`, `DTWEXBGS` (broad USD) |
| Crypto | `CBBTCUSD` |

Net liquidity recipe: `WALCL − WTREGEN − RRPONTSYD` (convert to the same units: WALCL and WTREGEN are $mn weekly, RRPONTSYD is $bn daily).

## Equity indexes (tested Dec 2026)
| Code | Series | Range | Notes |
|---|---|---|---|
| `SP500` | S&P 500 close | **last 10 years only** (licensing), Dec 2016 → | Lags a day behind the Nasdaq series |
| `NASDAQCOM` | Nasdaq Composite close | 1971 → | |
| `NASDAQ100` | Nasdaq-100 close (QQQ's index) | 1986 → | Use as the QQQ proxy |

Closes are 4pm New York. To compare with BTC, sample Coinbase hourly at 4pm ET (candle opening 15:00 ET), not the UTC-midnight close.
