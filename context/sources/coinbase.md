# Coinbase Exchange (public candles)

- **Connector:** `sources.get("coinbase", "<product>/<granularity>/<start>")`, e.g. `"BTC-USD/3600/2016-01-01"`
- **Auth:** none. About 10 req/s public limit; the connector paces itself and retries on 429.
- Returns `value` = close plus `open/high/low/close/volume`. Dates are **UTC**, tz-naive, candle open time.
- Full hourly BTC-USD from 2016 = ~96k rows, about 320 requests, **about 1 minute** cold. Cache TTL 6h.

## Gotchas
- **Bad prints in highs/lows.** 15 Apr 2017 has a low of **$0**, and Mar 2017 (when it was called GDAX) has −30% to −35% single-print wicks. **Don't rank intraday extremes on high/low.** Use hourly closes (peak close → trough close), or filter wicks.
- Coinbase is one venue. Flash crashes can differ by exchange (e.g. 10 Oct 2025 was much deeper on some venues than on Coinbase). Say "Coinbase BTC-USD" in footnotes.
- The latest candle is live/provisional. Flag "as of HH:00 UTC" when the story is about today.

## Tested series
| Code | Range | Rows |
|---|---|---|
| `BTC-USD/3600/2016-01-01` | 1 Jan 2016 → now, no gaps | ~95.8k |
