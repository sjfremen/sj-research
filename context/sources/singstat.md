# SingStat Table Builder (Singapore)

- **Connector:** `sources.get("singstat", "<resourceId>/<seriesNo>")`
- **Auth:** none. **Needs a browser-like User-Agent** (the connector sends one) or requests get dropped.
- **Search:** `python -m macro_insights search singstat "<keyword>"` (wraps `/api/table/resourceid?keyword=…&searchOption=all`)
- **Data:** `/api/table/tabledata/<resourceId>?seriesNoORrowNo=<seriesNo>&limit=5000`

## Gotchas
- `limit` caps **total data points**, not rows. Unfiltered pulls of big tables page slowly (a few rows per call). **Always filter with `seriesNoORrowNo`.**
- The `search=` query param doesn't match series names. Look up the seriesNo by pulling a small page first, or from the table on the website.
- Period keys: `"1997 Jan"` (monthly), `"2024 1Q"` (quarterly), `"2024"` (annual). The connector maps them to period end.
- Values come as strings, and missing values as `"na"` / `"-"`; the connector coerces them.
- Trade data before 1999 is SITC 3, from 1999 SITC 4.1, and before 2003 it excludes trade with Indonesia (table footnote). Mention this if a chart leans on pre-2003 levels.

## Tested series
| Code | Series | Units | Range |
|---|---|---|---|
| `M450981/1.3` | Domestic exports: Integrated Circuits (monthly) | S$ thousand | Jan 1997 → |
| `M450981/1` | Domestic exports: Total Electronic Products | S$ thousand | Jan 1997 → |
| `M450981/1.1`…`1.8` | Disk drives, PCBs, ICs, PCs, telecoms, consumer, IC parts | S$ thousand | |
| `M213311/776` | Export price index SITC 776 (semiconductors, ICs, diodes), 2023=100 | Index | Jan 1985 → |

## Other useful tables
- `M213301`: Export price index by 2-digit SITC (monthly). `M213291`: 1-digit.
- `M451121`: merchandise exports of machinery and equipment (monthly).
- `T010001` / `T010002`: trade value / volume by commodity and market.
