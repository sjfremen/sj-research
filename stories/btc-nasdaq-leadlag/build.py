"""Does Bitcoin lead or lag the Nasdaq-100 (QQQ's index), the Nasdaq Composite and the S&P 500?

Daily log returns, with BTC priced at 4pm New York (the US equity close) from Coinbase hourly candles,
so both sides cover the same window. Lead/lag = correlation of one asset's return with the other's
return on the next trading day. Main lines: rolling 1-year (252 trading days) correlations.
Side panel: same-day correlation by calendar year.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from macro_insights import sources
from macro_insights.config import BRAND

START = "2017-01-01"
WINDOW = 252                # rolling window, trading days (~1 year)
CLOSE_HOUR = 16          # ET, the US equity close
MAIN = ("NASDAQ100", "Nasdaq-100")
OTHERS = (("NASDAQNQUSSG", "Small-cap growth"), ("SP500", "S&P 500"), ("NASDAQCOM", "Nasdaq Composite"))
RECENT_YEARS = 3          # footnote: peers' same-day correlation over the last N years
DECOUPLE_YEAR = 2023      # annotated: BTC ran on its own news (FTX aftermath, banking crisis, ETF approval)
SAMPLE = 5                  # plot every 5th trading day (weekly) to keep the spec small


def btc_at(hourly: pd.Series, hour_et: int) -> pd.Series:
    """BTC price at HH:00 New York time each day = close of the candle that opened an hour earlier."""
    ny = hourly.index.tz_localize("UTC").tz_convert("America/New_York")
    s = pd.Series(hourly.values, index=ny)
    s = s[s.index.hour == hour_et - 1]
    s.index = pd.DatetimeIndex(s.index.date)
    return s[~s.index.duplicated()]


def returns(eq: pd.Series, btc: pd.Series) -> pd.DataFrame:
    d = pd.concat([np.log(eq).rename("stk"), np.log(btc).rename("btc")], axis=1, join="inner").dropna()
    return d.diff().dropna()


def lead_lag(r: pd.DataFrame) -> dict:
    return {"same": r.btc.corr(r.stk), "btc_leads": r.btc.shift(1).corr(r.stk), "eq_leads": r.stk.shift(1).corr(r.btc)}


def build(refresh: bool = False) -> dict:
    df, _ = sources.get("coinbase", "BTC-USD/3600/2016-01-01", refresh)
    hourly = df.set_index("date")["close"]
    hourly = hourly[~hourly.index.duplicated()]
    b_close = btc_at(hourly, CLOSE_HOUR)

    eq = {code: sources.series("fred", code, refresh) for code, _ in (MAIN, *OTHERS)}
    eq = {k: v[v.index >= START] for k, v in eq.items()}
    r = returns(eq[MAIN[0]], b_close)
    n = len(r)
    noise = 1.96 / np.sqrt(n)
    full = lead_lag(r)
    others = {name: lead_lag(returns(eq[code], b_close)) for code, name in OTHERS}

    # Peers over the recent window: is the Nasdaq-100 a fair proxy?
    def recent(code):
        x = returns(eq[code], b_close)
        x = x[x.index > x.index[-1] - pd.Timedelta(days=365 * RECENT_YEARS)]
        return float(x.btc.corr(x.stk))
    recent3 = {name: recent(code) for code, name in (MAIN, *OTHERS)}
    peer_vals = [recent3[name] for _, name in OTHERS]

    # The claim: no one-day lead either way, but a real same-day link (all indexes).
    for d in (full, *others.values()):
        assert abs(d["btc_leads"]) < noise and abs(d["eq_leads"]) < noise, "a one-day lead/lag is significant; rewrite"
        assert d["same"] > 0.2, "same-day link too weak for the headline"

    roll = pd.DataFrame({
        "same": r.btc.rolling(WINDOW).corr(r.stk),
        "btc_leads": r.btc.shift(1).rolling(WINDOW).corr(r.stk),
        "eq_leads": r.stk.shift(1).rolling(WINDOW).corr(r.btc),
    }).dropna()
    band = 1.96 / np.sqrt(WINDOW)
    inside = float(((roll.btc_leads.abs() < band) & (roll.eq_leads.abs() < band)).mean() * 100)
    last = roll.index[-1]
    plot = roll.iloc[::-1].iloc[::SAMPLE].iloc[::-1]  # every 5th day, always keeping the latest

    # Annotation: the 2023–24 decoupling (ETF approval rally on crypto-specific news)
    lv = pd.concat([b_close.rename("btc"), eq[MAIN[0]].rename("stk")], axis=1, join="inner").dropna()
    yr = lv[lv.index.year == DECOUPLE_YEAR]
    prev = lv[lv.index.year == DECOUPLE_YEAR - 1].iloc[-1]
    btc_y, stk_y = (yr.btc.iloc[-1] / prev.btc - 1) * 100, (yr.stk.iloc[-1] / prev.stk - 1) * 100
    trough_t = roll.same[f"{DECOUPLE_YEAR}":f"{DECOUPLE_YEAR + 1}"].idxmin()
    trough = float(roll.same[trough_t])
    assert btc_y > 2 * stk_y and trough < 0.2, "2023 decoupling note no longer holds"

    # Side panel: same-day correlation by calendar year
    rows = [{"year": int(y), "corr": round(float(g.btc.corr(g.stk)), 2), "n": len(g)} for y, g in r.groupby(r.index.year)]
    partial = rows[-1]["n"] < 240

    def pts(col):
        return [[t.strftime("%Y-%m-%d"), round(float(v), 3)] for t, v in plot[col].items()]

    def f2(v):
        return ("−" if v < 0 else "+" if v > 0 else "") + f"{abs(v):.2f}"

    series = [
        {"id": "eq_leads", "label": "Nasdaq leads by a day", "color": "ochre", "width": 2, "data": pts("eq_leads"),
         "end": {"text": f2(roll.eq_leads.iloc[-1])}},
        {"id": "btc_leads", "label": "BTC leads by a day", "color": "teal", "width": 2, "data": pts("btc_leads"),
         "end": {"text": f2(roll.btc_leads.iloc[-1])}},
        {"id": "same", "label": "Same day", "color": "plum", "width": 3, "data": pts("same"),
         "end": {"text": f2(roll.same.iloc[-1])}},
    ]

    return {
        "meta": {
            "kicker": ["Bitcoin", "Lead or lag vs US stocks"],
            "headline": "Bitcoin doesn't lead the Nasdaq. It moves with it.",
            "subtitle": ("Rolling 1-year correlation of daily returns, Bitcoin vs Nasdaq-100: "
                         "[[plum:same day]], [[teal:BTC leads by a day]], [[ochre:Nasdaq leads by a day]]"),
            "notes": [
                f"BTC priced at 4pm New York (Coinbase hourly) to match the stock close. Grey band ±{band:.2f}: where a zero "
                f"correlation lands 95% of the time over {WINDOW} days. Whole period: same day {full['same']:.2f}, BTC leads "
                f"{f2(full['btc_leads'])}, Nasdaq leads {f2(full['eq_leads'])}. Small-cap growth, the S&P 500 and the Composite "
                f"give the same picture ({min(peer_vals):.2f}–{max(peer_vals):.2f} vs {recent3[MAIN[1]]:.2f} over the last "
                f"{RECENT_YEARS} years; no lead either way). Panel: calendar-year correlation" + (f"; {rows[-1]['year']} to date." if partial else "."),
            ],
            "source": f"Coinbase Exchange BTC-USD; FRED (Nasdaq OMX, S&P Dow Jones Indices), {r.index[0]:%b %Y}–{r.index[-1]:%b %Y}",
            "handle": BRAND,
            "facts": {
                "days": n, "noise_full": round(noise, 3), "full": {k: round(float(v), 3) for k, v in full.items()},
                "recent_same_day": {k: round(v, 3) for k, v in recent3.items()},
                "others": {k: {kk: round(float(vv), 3) for kk, vv in v.items()} for k, v in others.items()},
                "band_1y": round(band, 3), "pct_inside_band": round(inside, 1),
                "latest": {"date": str(last.date()), **{k: round(float(roll[k].iloc[-1]), 3) for k in roll}},
                "decouple": {"year": DECOUPLE_YEAR, "btc_pct": round(btc_y, 1), "nasdaq_pct": round(stk_y, 1),
                             "trough": [str(trough_t.date()), round(trough, 3)]},
                "same_day_by_year": {r_["year"]: r_["corr"] for r_ in rows},
            },
        },
        "chart": {
            "type": "leadlag",
            "y": {"ticks": [-0.2, 0, 0.2, 0.4, 0.6, 0.8], "domain": [-0.3, 0.8], "format": "plain", "ref": 0, "unit": "corr."},
            "x": {"domain": [f"{plot.index[0].year}-01-01", f"{last.year + 1}-01-01"],
                  "ticks": [f"{y}-07-01" for y in range(plot.index[0].year, last.year + 1)]},
            "series": series,
            "noise": round(band, 3),
            "notes": [{"at": [trough_t.strftime("%Y-%m-%d"), round(trough, 3) + 0.02], "pos": [trough_t.strftime("%Y-%m-%d"), 0.67],
                       "anchor": "middle", "valign": "bottom",
                       "text": ["ETF approval rally", f"BTC {btc_y:+.0f}% in {DECOUPLE_YEAR} vs Nasdaq {stk_y:+.0f}%,",
                                "mostly on crypto-specific news"]}],
            "marginRight": 330,
            "panel": {"title": "Same day, by year", "sub": ["Correlation of daily returns,", f"Bitcoin vs {MAIN[1]}"],
                      "rows": rows, "partial": partial, "all": round(float(full["same"]), 2), "domain": [-0.2, 0.7]},
        },
        "table": [{"date": t.date(), "same_day": round(float(v.same), 4), "btc_leads_1d": round(float(v.btc_leads), 4),
                   "nasdaq_leads_1d": round(float(v.eq_leads), 4)} for t, v in roll.iterrows()],
    }
