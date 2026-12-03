# Bitcoin's daily moves in standard deviations

**Question:** Scaled to its own recent volatility, how often does Bitcoin have days that "shouldn't happen"? Has that changed as it matured?

**Data:** Coinbase BTC-USD hourly closes, resampled to UTC daily closes, Apr 2016 to today. The first 90 days are used to build the yardstick.

**Method:** each day's close-to-close log return is divided by the standard deviation of daily returns over the prior 90 days (excluding the day itself). Days beyond ±3σ are highlighted. The counts are compared with a normal distribution: P(Z ≤ −3) ≈ 0.135%.

## Findings (3 Dec 2026 build)
- 3,899 days. **40 days at −3σ or worse, against 5.3 expected under a normal distribution (≈8×).** 15 at −4σ or worse, against 0.12 expected (≈125×).
- Up-shocks are as common as down-shocks: 43 days at +3σ or better.
- No fading: there are 1–6 down-shock days every year, with 4 so far in 2026. Raw 10% crash days collapsed (from ~15 a year in 2017/18/21 to ~3 since 2024), but shocks relative to volatility didn't.
- Worst: 12 Mar 2020, −16.0σ (−39%). It's off the chart's ±8σ scale, so it's marked with an arrow.
- Today (to 14:00 UTC): −5.0σ (−10%), the biggest down day since 5 Feb 2026 (−6.9σ).
- Calendar UTC days (here) and rolling 24h windows give different moves for the same day.

## What came next (median BTC return after a −3σ day vs after any day)
- 7 days: −0.2% vs +0.6% (49% vs 54% of the time higher): a coin flip.
- 30 days: +2.8% vs +2.7%: no difference.
- **90 days: +21.6% vs +9.4% (72% vs 59% higher).** Shock days have tended to be good 3-month entry points. n = 39, the windows overlap, and the 2017 bull run inflates the means, so this panel shows medians.

## Suggested caption
Bitcoin has had 40 three-sigma down days since 2016 (a normal distribution would give 5). The week after is a coin flip, but 90 days later BTC was up a median 21.6%, and higher 72% of the time. 3 Dec was a −5σ day, the biggest since February.

## Follow-ups
- The same chart for SPX, gold and ETH: the fat-tail multiple side by side.
- Do 3σ days cluster (one shock followed by another within a week)?
- Use a GARCH or EWMA yardstick instead of a 90-day window: does the count hold?
