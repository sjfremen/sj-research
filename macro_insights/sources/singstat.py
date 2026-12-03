"""SingStat Table Builder API (Singapore Department of Statistics). No key.

Code format: "<resourceId>/<seriesNo>", e.g. "M450981/1.3" (IC domestic exports).
See context/sources/singstat.md for search tips and gotchas.
"""
from __future__ import annotations

import pandas as pd
import requests

BASE = "https://tablebuilder.singstat.gov.sg/api/table"
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}  # API rejects non-browser UAs


def search(keyword: str) -> list[dict]:
    r = requests.get(f"{BASE}/resourceid", params={"keyword": keyword, "searchOption": "all"},
                     headers=HEADERS, timeout=60)
    r.raise_for_status()
    return [{"id": x["id"], "title": x["title"]} for x in r.json()["Data"]["records"]]


def _parse_period(key: str) -> pd.Timestamp:
    """'1997 Jan' -> month end; '2024 1Q' -> quarter end; '2024' -> year end."""
    k = key.strip()
    if k[-2:] in ("1Q", "2Q", "3Q", "4Q"):
        return pd.Period(f"{k[:4]}Q{k[-2]}", freq="Q").to_timestamp(how="end").normalize()
    if len(k) == 4:
        return pd.Timestamp(f"{k}-12-31")
    return pd.Period(pd.to_datetime(k, format="%Y %b"), freq="M").to_timestamp(how="end").normalize()


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    resource_id, series_no = code.split("/", 1)
    r = requests.get(f"{BASE}/tabledata/{resource_id}",
                     params={"seriesNoORrowNo": series_no, "limit": 5000},
                     headers=HEADERS, timeout=60)
    r.raise_for_status()
    d = r.json()["Data"]
    rows = [row for row in d["row"] if row.get("seriesNo") == series_no]
    if not rows:
        raise ValueError(f"SingStat {code}: series not found")
    row = rows[0]
    df = pd.DataFrame(
        {"date": [_parse_period(c["key"]) for c in row["columns"]],
         "value": pd.to_numeric([c["value"] for c in row["columns"]], errors="coerce")}
    ).dropna().sort_values("date").reset_index(drop=True)
    meta = {
        "title": row["rowText"],
        "table": d["title"],
        "units": row.get("uoM"),
        "frequency": d.get("frequency"),
        "source_name": f"SingStat ({d.get('datasource', '').title()})",
        "data_last_updated": d.get("dataLastUpdated"),
        "footnote": d.get("footnote"),
        "url": f"https://tablebuilder.singstat.gov.sg/table/TS/{resource_id}",
    }
    return df, meta
