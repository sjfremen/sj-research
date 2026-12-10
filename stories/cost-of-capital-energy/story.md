# The cost of capital and energy, 1958–2026

## Question
How expensive are capital and energy together now, compared with history, and how fast is that changing?

## Data
- FRED, monthly:
  - GS10 (10-year Treasury yield);
  - CPILFESL (core CPI), which gives the real 10-year yield as GS10 minus core CPI inflation over the prior 12 months;
  - PPIENG (producer prices of fuels, related products and power) divided by CPIAUCSL, then indexed so the 1990–2019 average = 100.
- October 2025 CPI was never collected (government shutdown), so that month is interpolated.
- **Combined index:** the average of the two series' percentile ranks among all months from 1958 to the latest month, on a 0–100 scale.
- **12-month change:** the change in the combined index, in points. Each half contributes half its own rank change, so the two contributions add up to the total.

## Findings (to Oct 2026)
- **Combined index: 69.**
  - Higher than 89% of months since 1958.
  - Highest since Apr 2011.
  - Higher only in the early 1980s (peak 97, Sep 1982) and in 2007–11.
- **12-month change: +25 points** (45 → 69).
  - Faster than 98% of 12-month periods.
  - Earlier surges this fast: 1971, 1981, 1999, 2010.
  - Split: energy +14, real rate +10.
- **Real 10-year rate: 2.4%** (54th percentile); nominal 5.1%.
- **Energy: 130** (84th percentile); up 35% in 12 months, 97th percentile.

### Robustness
- **Deflating by PCE instead of CPI:** combined 66, 85th percentile, highest since May 2011, so the same conclusion. CPI was kept because it's the more familiar measure.
- **Other energy measures** (CPI energy, oil, producer energy divided by producer prices or the GDP deflator): all put today in the 83rd–94th percentile.
- **Nominal Baa yield in place of the real 10-year:** 76th–84th percentile, highest since 2011–2022 depending on the version.

### What followed earlier surges (20+ points in 12 months; 8 episodes, 1959–2021)
- **Recessions:** within 24 months after 3 of the 8 (1959, 1981, 1999), about the base rate.
- **Growth:** average real GDP growth over the following 12 months was about 2.9%, close to normal.
- **Stocks:** S&P real total return (Shiller data, to Sep 2023):
  - after surge months, about +4.0% over the next 12 months, against +7.6% for all months, and negative 40% of the time against 28%;
  - counted by episode, the median was about +9%.
- **The bad cases were late-cycle, with the Fed tightening:** 1959, 1981, 1999.
- **The benign ones were recoveries:** 1971, 1975, 2003, 2010, 2021.
- **2026 looks more supply-driven,** with energy leading, rising CPI and real GDP growth of 2.3%.

## Caveats
- The real rate before 2003 is the 10-year yield minus core CPI over the past 12 months, since TIPS start in 2003. It runs 2.4% now, against 2.8% for TIPS.
- Ranks use the full sample, so they show how a month looks with hindsight, not a real-time signal.
- Equal weights are a judgment call.
- Pre-1973 energy prices were regulated: Texas Railroad Commission prorationing, posted oil prices, and Federal Power Commission gas price caps. Those cheap months make today's percentile look higher.

## X caption
The combined cost of capital and energy (US real 10-year rate plus real producer energy prices) is the highest since 2011. It rose 25 points in a year, faster than 98% of years since 1958. Energy drove most of it.

## Follow-ups
- Rank energy from 1974 only, leaving out the regulated era.
- Compare with the Chicago Fed's financial conditions index (NFCI).
- Weight by spending: the energy share of GDP against interest costs.
- Chart the episode table: macro and equity outcomes after surges.
