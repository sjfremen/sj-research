"""FRED (St. Louis Fed). Uses the API if FRED_API_KEY is set, else the public graph CSV.

Code = FRED series id, e.g. "DGS10", "WALCL", "BAMLH0A0HYM2".
"""
from __future__ import annotations

import io

import pandas as pd
import requests

from ..config import FRED_API_KEY, USER_AGENT

API = "https://api.stlouisfed.org/fred"


def _api(series_id: str) -> tuple[pd.DataFrame, dict]:
    base = {"series_id": series_id, "api_key": FRED_API_KEY, "file_type": "json"}
    info = requests.get(f"{API}/series", params=base, timeout=60)
    info.raise_for_status()
    s = info.json()["seriess"][0]
    obs = requests.get(f"{API}/series/observations", params=base, timeout=60)
    obs.raise_for_status()
    df = pd.DataFrame(obs.json()["observations"])[["date", "value"]]
    meta = {"title": s["title"], "units": s["units"], "frequency": s["frequency"],
            "last_updated": s["last_updated"], "notes": s.get("notes", "")[:500]}
    return df, meta


def _csv(series_id: str) -> tuple[pd.DataFrame, dict]:
    # Keyless fallback. fredgraph.csv often drops non-browser clients, so prefer the API.
    try:
        r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": series_id},
                         headers={"User-Agent": USER_AGENT}, timeout=30)
        r.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            "FRED keyless CSV failed. Add FRED_API_KEY to .env "
            "(free: https://fred.stlouisfed.org/docs/api/api_key.html)") from exc
    df = pd.read_csv(io.StringIO(r.text))
    df.columns = ["date", "value"]
    return df, {"title": series_id, "units": None}


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    df, meta = _api(code) if FRED_API_KEY else _csv(code)
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")  # FRED uses "." for missing
    df = df.dropna().sort_values("date").reset_index(drop=True)
    meta.update(source_name="FRED", url=f"https://fred.stlouisfed.org/series/{code}")
    return df, meta
