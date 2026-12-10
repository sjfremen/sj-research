"""FRED (St. Louis Fed). Uses the API if FRED_API_KEY is set, else the public graph CSV.

Code = FRED series id, e.g. "DGS10", "WALCL", "BAMLH0A0HYM2".
"""
from __future__ import annotations

import io

import pandas as pd
import requests

from ..config import FRED_API_KEY, USER_AGENT

API = "https://api.stlouisfed.org/fred"


def _get(url: str, params: dict) -> requests.Response:
    """GET that never lets the API key reach an error message (requests puts the full URL in HTTPError)."""
    try:
        r = requests.get(url, params=params, timeout=60)
        r.raise_for_status()
        return r
    except requests.RequestException as exc:
        msg = str(exc).replace(FRED_API_KEY, "***") if FRED_API_KEY else str(exc)
        raise RuntimeError(f"FRED request failed for {params.get('series_id')}: {msg}") from None


def _api(series_id: str) -> tuple[pd.DataFrame, dict]:
    base = {"series_id": series_id, "api_key": FRED_API_KEY, "file_type": "json"}
    s = _get(f"{API}/series", base).json()["seriess"][0]
    obs = _get(f"{API}/series/observations", base)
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
