"""Bitcoin's daily moves in standard deviations: how often does it have days that "shouldn't happen"?

Each day's close-to-close return (UTC midnight, Coinbase BTC-USD) divided by the standard deviation
of daily returns over the prior 90 days (the yardstick excludes the day itself). Compared with what
a normal distribution would predict for the same number of days.
Right panel: forward returns after −3σ days.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from macro_insights import sources
from macro_insights.config import BRAND
from macro_insights.transforms import fmt_pct

SIGMA = 3.0          # highlight days beyond ±3σ
VOL_DAYS = 90        # trailing window for the yardstick
CLIP = 8.0           # y-axis limit; anything beyond gets an off-scale marker
HORIZONS = (7, 30, 90)  # forward-return windows after a −3σ day (calendar days)
START = "2016-01-01"
S = "σ"


def fmt_sigma(v: float) -> str:
    return ("−" if v < 0 else "+") + f"{abs(v):.1f}{S}"


def normal_tail(k: float) -> float:
    """P(Z <= -k) for a standard normal."""
    return 0.5 * math.erfc(k / math.sqrt(2))


def build(refresh: bool = False) -> dict:
    df, src = sources.get("coinbase", f"BTC-USD/3600/{START}", refresh)
    close = df.set_index("date")["close"]
    close = close[~close.index.duplicated()]
    end = close.index[-1]
    # Candles are stamped at their start: data runs to the candle close, or to the pull time if that candle is still open.
    as_of = min(end + pd.Timedelta(hours=1), pd.Timestamp(src.get("fetched_at", 0), unit="s"))
    as_of = max(as_of, end)
    daily = close.resample("1D").last().dropna()
    ret = np.log(daily).diff()
    sd = ret.rolling(VOL_DAYS).std().shift(1)
    z = (ret / sd).dropna()
    pct = (np.exp(ret) - 1) * 100

    n = len(z)
    down, up = z[z <= -SIGMA], z[z >= SIGMA]
    down4 = int((z <= -4).sum())
    exp3, exp4 = n * normal_tail(SIGMA), n * normal_tail(4)
    ratio = len(down) / exp3
    assert ratio >= 3, "fat-tail claim too weak; rewrite headline"

    # Today (or the latest day) and the last time a down day was bigger.
    last_t = z.index[-1]
    is_live = last_t.normalize() == end.normalize() and end.hour < 23
    last_z = float(z.iloc[-1])
    bigger = z[(z.index < last_t) & (z <= last_z)]
    since = bigger.index[-1] if (last_z < 0 and len(bigger)) else None

    # What happened next: forward returns from the shock day's close, vs from any day's close.
    after = []
    for hzn in HORIZONS:
        fwd = (daily.shift(-hzn) / daily - 1) * 100
        e, a = fwd.reindex(down.index).dropna(), fwd.reindex(z.index).dropna()
        after.append({"days": hzn, "n": len(e), "shock_median": round(float(e.median()), 1),
                      "shock_up": round(float((e > 0).mean() * 100)), "all_median": round(float(a.median()), 1),
                      "all_up": round(float((a > 0).mean() * 100))})
    long = after[-1]
    assert long["shock_median"] > long["all_median"], "90d rebound claim no longer holds; rewrite panel note"

    worst_t = z.idxmin()
    per_year = down.groupby(down.index.year).size().reindex(range(z.index[0].year, end.year + 1), fill_value=0)

    def pt(t):
        v = float(z[t])
        return {"date": t.strftime("%Y-%m-%d"), "z": round(v, 2), "ret": round(float(pct[t]), 2),
                "sd": round(float(sd[t]) * 100, 2),
                "kind": "down" if v <= -SIGMA else "up" if v >= SIGMA else "in"}

    labels = [{"date": worst_t.strftime("%Y-%m-%d"),
               "text": [f"{worst_t:%b %Y}", f"{fmt_sigma(z[worst_t])}, {fmt_pct(pct[worst_t])}"], "offscale": z[worst_t] < -CLIP}]

    return {
        "meta": {
            "kicker": ["Bitcoin", "Daily moves in standard deviations"],
            "headline": f"Bitcoin has had {len(down)} three-sigma down days since {z.index[0]:%Y}.",
            "subtitle": (f"Daily return in {S} of the prior {VOL_DAYS} days' moves. "
                         f"[[plum:Down]] and [[teal:up]] days beyond ±{SIGMA:.0f}{S}; "
                         f"[[ochre:{last_t:%-d %b %Y}{' intraday' if is_live else ''}]]"),
            "notes": [
                f"{n:,} days. Beyond −{SIGMA:.0f}{S}: {len(down)}; beyond −4{S}: {down4}; beyond +{SIGMA:.0f}{S}: {len(up)}. Close-to-close, UTC days. Forward returns from the "
                f"shock day's close; windows can overlap. "
                + (f"{last_t:%-d %b} figure as of {as_of:%H:%M} UTC, provisional." if is_live else f"Latest day {last_t:%-d %b %Y}."),
            ],
            "source": f"Coinbase Exchange BTC-USD, {z.index[0]:%b %Y}–{end:%b %Y}",
            "handle": BRAND,
            "facts": {
                "days": n, "down3": len(down), "up3": len(up), "down4": down4,
                "expected_down3": round(exp3, 2), "expected_down4": round(exp4, 3), "ratio_down3": round(ratio, 1),
                "latest": [str(last_t.date()), round(last_z, 2), round(float(pct.iloc[-1]), 2)],
                "biggest_since": str(since.date()) if since is not None else None,
                "worst": [str(worst_t.date()), round(float(z[worst_t]), 1)],
                "down3_by_year": {int(k): int(v) for k, v in per_year.items()},
                "after_down3": after,
            },
        },
        "chart": {
            "type": "sigmadots",
            "series": [],
            "y": {"ticks": [-8, -6, -4, -2, 0, 2, 4, 6, 8], "domain": [-CLIP, CLIP], "format": "signed", "ref": 0, "unit": S},
            "x": {"domain": [f"{z.index[0].year}-01-01", f"{end.year + 1}-01-01"],
                  "ticks": [f"{y}-07-01" for y in range(z.index[0].year, end.year + 1)]},
            "band": SIGMA,
            "marginRight": 330,
            "after": {"title": f"After a −{SIGMA:.0f}{S} day", "rows": after, "n": after[0]["n"]},
            "points": [pt(t) for t in z.index],
            "labels": labels,
            # latest day: its own dot colour plus a bare value label (no box, no leader)
            "tag": {"date": last_t.strftime("%Y-%m-%d"), "text": f"{fmt_sigma(last_z)}, {fmt_pct(float(pct.iloc[-1]))}"},
        },
        "table": [{"date": t.date(), "return_pct": round(float(pct[t]), 3), "sd_90d_pct": round(float(sd[t]) * 100, 3),
                   "sigma": round(float(z[t]), 3)} for t in z.index],
    }
