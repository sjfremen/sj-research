"""Bitcoin crash days: every 24-hour drop of 10%+ since 2016, plotted over time.

Drop = fall from the highest hourly close to a later hourly close within any 24-hour window
(Coinbase BTC-USD). Closes, not highs/lows: Coinbase has bad prints (a $0 low in Apr 2017).
Events within 7 days of each other count once (the worst).
"""
from __future__ import annotations

import pandas as pd

from macro_insights import sources
from macro_insights.transforms import distinct_extremes, fmt_pct

THRESHOLD = -10.0     # % fall within 24h that counts as a crash day
SEPARATION = "7D"     # one event per week
WINDOW = "24h"
START = "2016-01-01"
LIVE_HOURS = 48       # an event this close to the data end is "today's"
PEAK_YEARS = (2017, 2018, 2021)


def build(refresh: bool = False) -> dict:
    df, _ = sources.get("coinbase", f"BTC-USD/3600/{START}", refresh)
    close = df.set_index("date")["close"]
    drop = (close / close.rolling(WINDOW).max() - 1) * 100
    end = close.index[-1]

    ev = distinct_extremes(drop, SEPARATION, threshold=THRESHOLD)
    rows = []
    for t, v in ev.items():
        win = close.loc[t - pd.Timedelta(WINDOW) + pd.Timedelta("1h"):t]
        rows.append({"date": t, "drop": float(v), "from": float(win.max()), "to": float(close[t]),
                     "hours": int((t - win.idxmax()).total_seconds() // 3600)})
    events = pd.DataFrame(rows)
    events["rank"] = events["drop"].rank(method="min").astype(int)

    latest = events.iloc[-1]
    is_live = (end - latest["date"]) <= pd.Timedelta(hours=LIVE_HOURS)
    worse_before = events[(events.date < latest.date) & (events["drop"] <= latest["drop"])]
    worst_since = worse_before.iloc[-1] if len(worse_before) else None

    counts = events.groupby(events.date.dt.year).size().reindex(range(int(START[:4]), end.year + 1), fill_value=0)
    recent = counts.loc[2024:]
    peak_avg = counts.loc[list(PEAK_YEARS)].mean()
    assert recent.mean() < peak_avg / 2, "headline claim ('rarer') no longer holds; rewrite it"

    worst = events.loc[events["drop"].idxmin()]
    when = "today's" if is_live else f"{latest.date:%-d %b}'s"
    accent = (f"{when} was the worst since {worst_since.date:%Y}." if worst_since is not None
              else f"{when} was the worst on record.")

    def ev_json(r, label=None, highlight=False):
        return {"date": r.date.strftime("%Y-%m-%d %H:00"), "value": round(r["drop"], 1),
                "from": round(r["from"]), "to": round(r["to"]), "hours": int(r.hours),
                "label": label, "highlight": highlight}

    labelled = {worst.date: [f"{worst.date:%b %Y}", f"{fmt_pct(worst['drop'])} in {worst.hours}h"]}
    if worst_since is not None:
        labelled[worst_since.date] = [f"{worst_since.date:%b %Y}", fmt_pct(worst_since["drop"])]
    for _, r in events[events.date.dt.year == 2018].nsmallest(1, "drop").iterrows():
        labelled[r.date] = [f"{r.date:%b %Y}", fmt_pct(r["drop"])]

    pts = [ev_json(r, labelled.get(r.date)) for _, r in events.iloc[:-1].iterrows()]
    pts.append(ev_json(latest, [f"{'Today' if is_live else latest.date.strftime('%-d %b')} {fmt_pct(latest['drop'])}"],
                       highlight=True))

    return {
        "meta": {
            "kicker": ["Bitcoin", "24-hour crashes since 2016"],
            "headline": "Bitcoin's 10% crash days have become rare,",
            "accent": accent,
            "subtitle": (f"Largest fall within any 24 hours, every drop of {abs(THRESHOLD):.0f}% or more. "
                         f"[[coral:{'Today' if is_live else 'Latest'}]] highlighted. "
                         f"Top row: crash days per year"),
            "notes": [
                f"Fall from the highest hourly close to a later close within 24 hours; drops less than 7 days apart "
                f"count once. {len(events)} events. Latest data {end:%-d %b %Y %H:00} UTC"
                + ("; today's figure is provisional." if is_live else "."),
            ],
            "source": f"Coinbase Exchange BTC-USD hourly candles, {pd.Timestamp(START):%b %Y}–{end:%b %Y}",
            "handle": "@samjrule",
            "facts": {
                "events": len(events),
                "latest": [str(latest.date), round(latest["drop"], 1), int(latest["rank"])],
                "worst_since": [str(worst_since.date), round(worst_since["drop"], 1)] if worst_since is not None else None,
                "worst_ever": [str(worst.date), round(worst["drop"], 1)],
                "counts_by_year": {int(k): int(v) for k, v in counts.items()},
                "peak_years_avg": round(peak_avg, 1), "since_2024_avg": round(recent.mean(), 1),
            },
        },
        "chart": {
            "type": "dots",
            "marginTop": 34,
            "y": {"ticks": [0, -10, -20, -30, -40, -50], "domain": [-50, 0], "format": "pct", "ref": 0},
            "x": {"domain": [START, f"{end.year + 1}-01-01"],
                  "ticks": [f"{y}-07-01" for y in range(int(START[:4]), end.year + 1)]},
            "series": [],
            "events": pts,
            "counts": [{"year": int(y), "n": int(n)} for y, n in counts.items()],
        },
        "table": [{"date": r.date, "drop_pct": round(r["drop"], 2), "from_usd": round(r["from"]),
                   "to_usd": round(r["to"]), "hours": r.hours, "rank": r["rank"]}
                  for _, r in events.iterrows()],
    }
