# State Street SPDR ETFs (`ssga`)

**What:** daily NAV, shares outstanding and total net assets per SPDR ETF, from the issuer's public spreadsheet.
**Auth:** none. URL: `https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-<ticker>.xlsx`
**Code:** ticker, e.g. `SPY`, `GLD`, `SPDW`. Needs `openpyxl`.

## Gotchas
- **NAV is not split-adjusted.** The connector detects splits (NAV jumps by ~k while shares outstanding move by ~1/k the same day) and scales history; `meta["splits"]` lists them. SPSM 3:1 and SPEM 2:1 on 2017-10-16.
- **Price return only:** no distribution history in the file (tried `dist-`/`distributions-` URLs: 404). Understates total return by roughly the yield.
- First rows of some funds have NAV 0 at inception; filter `value > 0`.
- Flows = Δshares × NAV (shares column), if needed.

## Tested tickers
SPY, SPSM, SPMD, MDY, SPDW, SPEM, RWR, GLD, SPYG, SPYV, SLYG, SLYV, SPYD, SDY, LGLV, SMLV, ONEV, XLY (2:1 split 2025-12-05, auto-adjusted), ONEY, ONEO, QUS, MMTM, XLK, XLU, XLE, XLF, KRE (all to 4 Dec 2026).

## Not available elsewhere (checked 2026-12-07)
- iShares (IBIT, IVV): fund download returns the HTML product page.
- Farside (BTC ETF flows), ICI (fund flows): bot walls; not worked around.
- FRED ICE BofA total-return indexes: history now starts Dec 2023.
