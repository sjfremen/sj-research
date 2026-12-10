"""Asset-class heatmap: asset classes (rows, largest market first) by calendar year (columns),
shaded by return, with the current year outlined.

Returns from macro_insights/assetclasses.py. Market sizes only order the rows
and label them; anchors and URLs are in facts.yaml.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from macro_insights import assetclasses as A
from macro_insights import sources
from macro_insights.config import BRAND

FIRST_YEAR = 2016
CAP = 40  # colour saturates at ±40%; bigger moves get full colour and bold text
MACRO_CAP = 8  # macro pane colour saturates at 8%
# Bottom pane: US inflation (Dec/Dec) and GDP growth (Q4/Q4); FRED code, label, periods per year
MACRO = [("CPIAUCSL", "CPI", 12), ("CPILFESL", "Core CPI", 12), ("PCEPI", "PCE prices", 12),
         ("PCEPILFE", "Core PCE", 12), ("GDPC1", "Real GDP", 4), ("GDP", "Nominal GDP", 4)]
FACTS = yaml.safe_load((Path(__file__).parent / "facts.yaml").read_text())


def fp(v: float) -> str:
    s = "−" if v < 0 else "+"
    return f"{s}{abs(v):.0f}%" if abs(v) >= 10 else f"{s}{abs(v):.1f}%"


def fsize(tn: float) -> str:
    return f"${tn:.0f}T" if tn >= 10 else f"${tn:.1f}T"


def macro_rows(years: list[int], refresh: bool) -> tuple[list[dict], dict]:
    """Year-end over year-end growth; the current (incomplete) year shows the latest year-on-year rate."""
    rows, latest = [], {}
    for code, label, per in MACRO:
        s = sources.series("fred", code, refresh).dropna()
        ye = s.groupby(s.index.year).last()
        cells = []
        for y in years:
            if y < s.index[-1].year or (y == s.index[-1].year and s.index[-1].month > 12 - 12 // per):
                v, mark = (ye[y] / ye[y - 1] - 1) * 100, ""
            else:  # year not finished in the data: latest y/y
                # by date, not position: a missing month (e.g. CPI Oct 2025, never collected) must not
                # turn a 12-month change into a 13-month one
                base_t = s.index[-1] - pd.DateOffset(months=12)
                assert base_t in s.index, f"{code}: no observation for {base_t:%b %Y}, so no year-on-year rate"
                v, mark = (s.iloc[-1] / s[base_t] - 1) * 100, "†"
            cells.append({"v": round(float(v), 2), "text": f"{v:.1f}%" + mark})
        base = s[s.index.year == years[0] - 1].iloc[-1]
        yrs = (s.index[-1] - s[s.index.year == years[0] - 1].index[-1]).days / 365.25
        ann = ((s.iloc[-1] / base) ** (1 / yrs) - 1) * 100
        if label in ("Core CPI", "Core PCE", "Nominal GDP"):  # footnote names one month per family
            assert latest.get(label.replace("Core ", "").replace("PCE", "PCE prices").replace("Nominal", "Real")) == (f"{s.index[-1]:%b}" if per == 12 else f"Q{(s.index[-1].month - 1) // 3 + 1}"), f"{label} ends in a different month from its headline series"
        rows.append({"name": label, "cells": cells, "ann": {"v": round(float(ann), 2), "text": f"{ann:.1f}%"}})
        q = (s.index[-1].month - 1) // 3 + 1
        latest[label] = f"{s.index[-1]:%b}" if per == 12 else f"Q{q}"
    return rows, latest


def build(refresh: bool = False) -> dict:
    lv, info = A.levels(refresh)
    lv, last_dt = A.common_cutoff(lv)
    lag_end = {k: lv[k].index[-1] for k in A.LAGGED if lv[k].index[-1] < last_dt}  # only those that stop before the cut-off get a †
    monthly = {k: bool((lv[k].index[-24:].day == 1).all()) for k in lag_end}
    lag_note = "†" + ", ".join(f"{s.lower()} to {lag_end[k]:{'%b' if monthly[k] else '%-d %b'}}" for k, s, _, _ in A.ASSETS if k in lag_end)
    last_year = last_dt.year
    t = A.yearly(lv, FIRST_YEAR, last_year)
    ann = A.annualised(lv, FIRST_YEAR)
    size = A.sizes(lv, FACTS["sizes"], refresh)
    assert set(size) | A.UNSIZED == {a[0] for a in A.ASSETS}, "every asset needs a size or to be listed as unsized"

    sized = sorted((a for a in A.ASSETS if a[0] in size), key=lambda a: -size[a[0]]["usd_tn"])
    order = sized + [a for a in A.ASSETS if a[0] in A.UNSIZED]  # unsized rows last, in list order
    years = [int(y) for y in t.index]
    rows = [{"k": k, "name": name, "size": fsize(size[k]["usd_tn"]) if k in size else "",
             "cells": [{"v": round(float(t.loc[y, k]), 2),
                        "text": fp(t.loc[y, k]) + ("†" if k in lag_end and y == last_year else "")} for y in years],
             "ann": {"v": round(float(ann[k]), 2), "text": fp(ann[k])}} for k, _, name, _ in order]
    mrows, mlatest = macro_rows(years, refresh)
    best = t.loc[last_year].idxmax()
    names = {k: n for k, _, n, _ in A.ASSETS}

    return {
        "meta": {
            "kicker": ["Cross-asset", "Calendar-year returns"],
            "height": 1500,  # 4:5 portrait card: 17 assets + the economy pane
            "headline": f"Asset-class returns, {FIRST_YEAR}–{last_year}",
            "subtitle": (f"Largest market first. [[teal:Gains]] and [[rose:losses]] by calendar year; "
                         f"colour saturates at ±{CAP}%"),
            "notes": [
                f"Stocks and gold: price return, excl. dividends. Treasuries and T-bills include interest. "
                f"{last_year} to {last_dt:%-d %b}; " + lag_note + ". "
                f"Economy: inflation Dec/Dec, GDP Q4/Q4; †{last_year} latest year-on-year "
                f"(CPI {mlatest['CPI']}, PCE {mlatest['PCE prices']}, GDP {mlatest['Real GDP']}).",
            ],
            "source": "State Street SPDR, Zillow, FRED (BLS, BEA, Fed, EIA), Coinbase Exchange, US Treasury, Fed, MSCI, S&P, WGC",
            "handle": BRAND,
            "facts": {"order_by_size_usd_tn": {names[k]: round(size[k]["usd_tn"], 2) for k, _, _, _ in sized},
                      "size_method": {k: v["how"] for k, v in size.items()},
                      f"best_{last_year}": [names[best], round(float(t.loc[last_year, best]), 1)],
                      "annualised": {k: round(v, 1) for k, v in ann.items()},
                      "macro": {r["name"]: [c["v"] for c in r["cells"]] for r in mrows},
                      "as_of": str(last_dt.date()), "splits_adjusted": info["splits"]},
        },
        "chart": {"type": "heatmap", "years": years, "partial": not (last_dt.month == 12 and last_dt.day == 31),
                  "rows": rows, "cap": CAP,
                  "macro": {"title": "US economy", "sub": "inflation · growth", "rows": mrows, "cap": MACRO_CAP}, "highlight_year": last_year,
                  "ann_label": ["Annualised", f"{FIRST_YEAR}–{str(last_year)[2:]}"]},
        "table": [{"year": y, **{n: round(float(t.loc[y, k]), 2) for k, _, n, _ in order}} for y in years],
    }
