"""DBnomics: aggregator of IMF, OECD, ECB, BIS, Eurostat and national statistics. No key.

Code = "<provider>/<dataset>/<series>", e.g. "IMF/IFS/M.KR.TXG_FOB_USD".
Browse at https://db.nomics.world
"""
from __future__ import annotations

import pandas as pd
import requests

from ..config import USER_AGENT

API = "https://api.db.nomics.world/v22"


def search(query: str, limit: int = 20) -> list[dict]:
    r = requests.get(f"{API}/search", params={"q": query, "limit": limit},
                     headers={"User-Agent": USER_AGENT}, timeout=60)
    r.raise_for_status()
    return [{"code": f"{d['provider_code']}/{d['code']}", "name": d.get("name")}
            for d in r.json()["results"]["docs"]]


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    r = requests.get(f"{API}/series/{code}", params={"observations": 1, "format": "json"},
                     headers={"User-Agent": USER_AGENT}, timeout=60)
    r.raise_for_status()
    docs = r.json()["series"]["docs"]
    if not docs:
        raise ValueError(f"DBnomics {code}: not found")
    s = docs[0]
    period_start = pd.to_datetime(s["period_start_day"])
    freq = s.get("@frequency", "")
    # Use period end for consistency with other connectors.
    offset = {"monthly": pd.offsets.MonthEnd(0), "quarterly": pd.offsets.QuarterEnd(0),
              "annual": pd.offsets.YearEnd(0)}.get(freq)
    dates = period_start + offset if offset is not None else period_start
    df = pd.DataFrame({"date": dates, "value": pd.to_numeric(pd.Series(s["value"]), errors="coerce")})
    df = df.dropna().sort_values("date").reset_index(drop=True)
    meta = {"title": s.get("series_name", code), "frequency": freq, "units": None,
            "source_name": f"DBnomics ({s.get('provider_code')})",
            "url": f"https://db.nomics.world/{code}"}
    return df, meta
