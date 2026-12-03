# DBnomics (aggregator)

- **Connector:** `sources.get("dbnomics", "<provider>/<dataset>/<series>")`
- **Auth:** none. **Search:** `python -m macro_insights search dbnomics "<query>"`, or browse https://db.nomics.world
- Covers IMF, OECD, ECB, BIS, Eurostat, World Bank, and many national statistics offices. Good for cross-country series without writing one connector per country.

## Gotchas
- **Check the last date before trusting a series.** `IMF/IFS/*` stops around early 2025 (IMF retired IFS). Prefer the national source or the newer IMF datasets.
- Dates are mapped to period end for monthly/quarterly/annual data.
- Series codes are case-sensitive and dimension-ordered (e.g. `M.KR.TXG_FOB_USD` = monthly, Korea, goods exports FOB, USD).

## Tested series
| Code | Series | Range |
|---|---|---|
| `IMF/IFS/M.KR.TXG_FOB_USD` | Korea goods exports, USD mn | 2006 → Feb 2025 (stale) |
