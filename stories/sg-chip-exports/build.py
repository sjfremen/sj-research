"""Singapore chip exports: are volumes and prices booming together?

Volume = IC domestic export value / SITC 776 export price index.
Every number in the headline, labels and notes is computed here, so a refresh updates them.
"""
from __future__ import annotations

import pandas as pd

from macro_insights import sources
from macro_insights.transforms import episodes, fmt_month, fmt_pct, mma, yoy

BOOM_VOL, BOOM_PX = 30, 0  # shading rule: volume YoY >= +30% while prices rising


def build(refresh: bool = False) -> dict:
    val = sources.series("singstat", "M450981/1.3", refresh)   # IC domestic exports, S$ '000
    px = sources.series("singstat", "M213311/776", refresh)    # Export price index, SITC 776
    df = pd.concat({"val": val, "px": px}, axis=1, sort=True).dropna()
    df["vol"] = df.val / df.px

    vol = yoy(mma(df.vol)).dropna()
    price = yoy(mma(df.px)).dropna()
    value = yoy(mma(df.val)).dropna()
    last = vol.index[-1]

    boom = (vol >= BOOM_VOL) & (price > BOOM_PX)
    eps = episodes(boom)
    prior = [e for e in eps if e[1] < last - pd.DateOffset(months=12)]
    last_prior = prior[-1] if prior else None

    # Facts for annotations
    bust = vol["2001":"2002"].idxmin()
    short_pk = price["2021":"2023"].idxmax()
    vol_peak = vol[last - pd.DateOffset(months=12):].idxmax()

    headline_year = last_prior[0].year if last_prior else None
    ep_txt = " and ".join(f"{a.strftime('%b')}–{b.strftime('%b %Y')}" for a, b in eps)

    def pts(s):
        return [[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in s.items()]

    spec = {
        "meta": {
            "slug": "sg-chip-exports",
            "kicker": ["Singapore", f"Chip export booms since {vol.index[0].year}"],
            "headline": "Chip volumes and prices last boomed together",
            "accent": f"in {headline_year}." if headline_year else "for the first time.",
            "subtitle": "Singapore integrated circuit exports, [[blue:volume]] and [[coral:price]], "
                        "% change on a year earlier, 3-month average",
            "notes": [
                f"Volume = value / export price index (SITC 776). Shaded: volume +{BOOM_VOL}% or more "
                f"with prices rising ({ep_txt}).",
            ],
            "source": f"SingStat Table Builder, domestic exports of integrated circuits, "
                      f"{fmt_month(df.index[0])}–{fmt_month(last)}",
            "handle": "@samjrule",
            "facts": {
                "latest": fmt_month(last),
                "volume_yoy": round(vol.iloc[-1], 1),
                "price_yoy": round(price.iloc[-1], 1),
                "value_yoy": round(value.iloc[-1], 1),
                "volume_peak_12m": [fmt_month(vol_peak), round(vol[vol_peak], 1)],
                "boom_episodes": [[fmt_month(a), fmt_month(b)] for a, b in eps],
                "bust_2001": [fmt_month(bust), round(vol[bust], 1), round(price[bust], 1)],
                "shortage_price_peak": [fmt_month(short_pk), round(price[short_pk], 1), round(vol[short_pk], 1)],
            },
        },
        "chart": {
            "type": "line",
            "y": {"unit": "%", "ticks": [-50, -25, 0, 25, 50, 75, 100], "domain": [-58, 100],
                  "format": "signed", "ref": 0},
            "x": {"ticks": [f"{y}-01-01" for y in range(2000, last.year + 1, 5)]},
            "bands": [{"start": a.strftime("%Y-%m-%d"), "end": b.strftime("%Y-%m-%d")} for a, b in eps],
            "series": [
                {"id": "volume", "label": "Volume", "color": "blue", "width": 1.75, "data": pts(vol),
                 "end": {"text": f"Volume {fmt_pct(vol.iloc[-1])}"}},
                {"id": "price", "label": "Price", "color": "coral", "width": 3, "data": pts(price),
                 "end": {"text": f"Price {fmt_pct(price.iloc[-1])}", "pill": True}},
            ],
            "notes": [
                {"at": [bust.strftime("%Y-%m-%d"), float(price[bust])], "pos": ["2004-09-01", -36],
                 "text": [f"Both up in {headline_year}, then by {fmt_month(bust)}:",
                          f"volume {fmt_pct(vol[bust])}, price {fmt_pct(price[bust])}"]},
                {"at": [short_pk.strftime("%Y-%m-%d"), float(price[short_pk])], "pos": ["2018-06-01", 67],
                 "anchor": "middle", "valign": "bottom",
                 "text": [f"{short_pk.year - 1}–{str(short_pk.year)[2:]} shortage:",
                          f"price {fmt_pct(price[short_pk])}, volume {fmt_pct(vol[short_pk])}"]},
            ],
        },
        "table": [{"date": d.date(), "volume_yoy_3mma": round(vol[d], 2), "price_yoy_3mma": round(price[d], 2),
                   "value_yoy_3mma": round(value[d], 2)} for d in vol.index],
    }
    return spec
