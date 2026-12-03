# Analysis recipes

Helpers live in `macro_insights/transforms.py`. The goal is always a **claim with a number**, not a chart of a series.

## Transforms
| Need | Code | Notes |
|---|---|---|
| Smooth noisy monthly data | `mma(s, 3)` | Then `yoy()`. Label it "% change on a year earlier, 3-month average" |
| Year-on-year % | `yoy(s)` | Infers 12/4/52/252 periods from the index |
| Common base for comparing levels | `rebase(s, "2022-09-30")` | Label it "index <Mon YYYY> = 100" |
| Unusualness | `pct_rank(s)`, `zscore(s, window)` | "highest since…" usually beats a z-score in a headline |
| Regimes / episodes | `episodes(mask, min_len, merge_gap)` | Always state the rule in the footnote |
| "Last time this happened" | `last_time(mask, before=…)` | Headline gold. Exclude the current episode via `before` |
| Formatting | `fmt_pct(x)`, `fmt_month(t)` | True minus sign (−), signed % |

## Analysis patterns (from the reference charts)
1. **Value = price × volume decomposition.** If a price index exists, volume = value ÷ price. Ask whether a boom is real demand or just price. *(Singapore chips)*
2. **Group composite vs rest.** Weight members by a size measure (kWh, accounts, GDP) to build "group" vs "rest" and index both to a common date. *(PJM power bills: EIA-861M by state)*
3. **Analogue table.** Define 4–6 yes/no questions with thresholds. Score past episodes over explicit date windows, count matches ("5 of 5") and say what ended the closest analogue. *(Real-yield rises 2004–08 vs 2026)*
4. **Adjusted vs reported.** Recompute a popular metric with one distortion removed (BTC dominance ex-stablecoins) and report the gap. *(Stablecoins)*
5. **Regime shading from a rule.** E.g. altseason = 75%+ of the top ~35 alts beat BTC over 90 days for 10+ days. Store the rule as constants at the top of `build.py`.

## Checks before publishing
- Does the headline still hold if the threshold moves a little? Try ±20% on any rule.
- Is the latest point provisional or estimated? If so, say so in the footnote.
- Do the start and end dates in the footnote match the data actually plotted?
- Are numbers from reports in `facts.yaml` with a URL and access date?
