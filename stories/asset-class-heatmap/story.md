# Asset-class heatmap

**Question:** How has each major asset class done each year, ordered by how big the market is? Format after Jurrien Timmer's asset-class tables, with a US inflation/GDP pane underneath.

**Data:** `macro_insights/assetclasses.py` (returns); market sizes in `facts.yaml` (index market caps, World Gold Council) rolled forward by price, plus live US Treasury debt outstanding and BTC supply from the issuance schedule.

## Findings (to 4 Dec 2026)
- Order by size: S&P 500 ~$65T, US housing ~$50T (owner-occupied, Fed Z.1), Nasdaq-100 ~$38T, gold ~$27T, Treasuries ~$25T, developed ex-US ~$24T, EM ~$11T, T-bills ~$7.6T, consumer discretionary ~$6.7T, energy ~$2.4T, small caps ~$1.7T, Bitcoin ~$0.9T.
- 2026 so far: energy +41% leads by far; small caps +15%; S&P 500 +6.8%; gold −14%, Bitcoin −48%. Housing +0.7% to Oct (Zillow, seasonally adjusted; +1.1% y/y; flat since May).
- 2022 was the only year where only cash was positive; 2018 came close (Treasuries and T-bills).

- Added from Timmer's list: long Treasuries (−32% in 2022, −0.8% a year since 2016: the only negative annualised row), China (−21% in 2026), US 60/40 (+7.9% a year), US dollar (+4.0% in 2026), oil (+51% in 2026 to 1 Dec).
- Economy pane: CPI 4.1% y/y in Oct 2026, up from 2.7% in 2025 (Core 2.9%); real GDP 2.3% y/y (Q3), nominal 6.0%. 2021–22 inflation spike (CPI 7.2%, 6.4%) lines up with the 2022 asset sell-off.

## Caveats
- Sizes are approximate and mix methods (float-adjusted index caps vs gold's above-ground stock). Nasdaq-100 and discretionary overlap the S&P 500.

## X caption
Every major asset class, every year since 2016, biggest market first. 2026 so far: energy +41% on top, gold and Bitcoin at the bottom.

## Follow-ups
- [ ] Add IG corporate bonds (modelled from Moody's Baa yield) and Ethereum.
- Housing: Case-Shiller national, seasonally adjusted (price only, no rent; ~2-month lag, so its 2026 cell runs to Sep and is marked †). Smoothest row: never negative since 2016, +6.2% a year.
