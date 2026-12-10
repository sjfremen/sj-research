"""Zillow Home Value Index (ZHVI), free public CSV (no key).

Code = RegionName in the metro file, e.g. "United States" (the national row) or "New York, NY".
Series: all homes (single-family + condo), middle tier (33rd–67th percentile), smoothed, seasonally adjusted.
value = typical home value, USD. Dates are normalised to the first of the month (Zillow stamps month end),
matching FRED's monthly convention. Published around mid-month for the previous month.
"""
from __future__ import annotations

import io

import pandas as pd
import requests

from ..config import USER_AGENT

URL = "https://files.zillowstatic.com/research/public_csvs/zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    r = requests.get(URL, headers={"User-Agent": USER_AGENT}, timeout=120)
    r.raise_for_status()
    if not r.content.startswith(b"RegionID"):
        raise RuntimeError("zillow: response is not the ZHVI CSV")
    z = pd.read_csv(io.BytesIO(r.content))
    row = z[z.RegionName == code]
    if len(row) != 1:
        raise RuntimeError(f"zillow: expected one row for {code!r}, got {len(row)}")
    s = row.iloc[0, 5:].astype(float)  # first five columns are region metadata
    df = pd.DataFrame({"date": pd.to_datetime(s.index).to_period("M").to_timestamp(), "value": s.values})
    df = df.dropna().sort_values("date").reset_index(drop=True)
    meta = {"title": f"Zillow Home Value Index, {code} (all homes, mid tier, smoothed, SA)", "units": "USD",
            "frequency": "Monthly", "source_name": "Zillow Research (ZHVI)", "url": URL}
    return df, meta
