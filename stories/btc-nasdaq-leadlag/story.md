# Does Bitcoin lead or lag US stocks?

**Question:** Do BTC returns lead or lag the S&P 500, Nasdaq Composite and Nasdaq-100 (QQQ)? Sam expected BTC to lead. How has the relationship changed over time?

**Data:** Coinbase BTC-USD hourly, sampled at 4pm New York (the US close) so both sides cover the same hours; FRED `NASDAQ100`, `NASDAQCOM`, `SP500` daily closes. Jan 2017 → Dec 2026, ~2,500 trading days. Daily log returns.

## Findings (4 Dec 2026 build)
- **No one-day lead either way.** Whole period, Nasdaq-100: same day 0.27, BTC today vs Nasdaq tomorrow −0.03, Nasdaq today vs BTC tomorrow −0.01 (noise ±0.04). S&P 500 and Composite are the same. Lags of 2–3 days are also ~0.
- **What changed is the same-day link:** ~0 in 2017–19 (0.07, 0.07, −0.09), 0.40 in 2020, **0.60 in 2022**, 0.48 in 2025, 0.47 in 2026.
- The rolling 1-year lead/lag lines sit inside the ±0.12 noise band 87% of the time. The biggest excursion is 2020–21, when BTC's lead was *negative* (around −0.15: a BTC up day tended to precede a weaker Nasdaq day), not useful as a "BTC leads" signal.
- **2023–24 decoupling (annotated):** the rolling same-day correlation bottomed at 0.10 in Apr 2024. BTC +154% in 2023 vs Nasdaq-100 +54% (4pm closes), driven by crypto-specific news: FTX fallout (Nov 2022), the banking crisis (13 Mar 2023: BTC +20%, Nasdaq +1%), BlackRock's ETF filing (Jun 2023) and the run-up to spot ETF approval (Jan 2024). Quarterly correlation was 0.07 in Q2 2023 and 0.01 in Q4 2023. Since the ETFs launched it has climbed back to ~0.5.
- (Not on the chart; the panel now shows same-day correlation by year.) **Why it can look like BTC leads:** it trades while stocks are closed. BTC's 4pm→10am move (weekends included) correlates 0.19 with the Nasdaq-100's next session overall, and **0.42 in 2026**. That's BTC pricing the same news first, not predicting it; Nasdaq futures also trade overnight on weekdays.
- Weekly returns: a faint BTC-leads-by-a-week correlation (0.10), barely above noise (±0.09). Not used.
- Method trap: a UTC-midnight BTC close is 3–4 hours after the US close; always align timestamps before testing lead/lag.

## Caption (X)
Does Bitcoin lead the Nasdaq? Not by a day, in either direction. Since 2017 the lagged correlations are noise. What's changed is how tightly they move together on the same day: ~0 before 2020, 0.60 in 2022, ~0.5 now.

## Follow-ups
- [ ] Intraday (hourly) lead/lag using Nasdaq futures or QQQ hourly bars (needs a free intraday equity source).
- [ ] Same chart vs gold, DXY and 10y yields: which macro asset is BTC closest to now?
- [ ] Does the same-day correlation rise in sell-offs (asymmetric coupling)?
- [ ] ETH and SOL vs Nasdaq: is the coupling BTC-specific?
