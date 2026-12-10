"""US Treasury Fiscal Data API (no key). Monthly Statement of the Public Debt, table 1.

Code = security class, e.g. "Bills", "Notes", "Bonds", "Treasury Inflation-Protected Securities",
"Floating Rate Notes", or "_" (total marketable). value = outstanding, USD trillions, month end.
"""
from __future__ import annotations

import pandas as pd
import requests

from ..config import USER_AGENT

URL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/debt/mspd/mspd_table_1"


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    params = {"fields": "record_date,security_type_desc,security_class_desc,total_mil_amt",
              "filter": f"security_type_desc:eq:Marketable,security_class_desc:eq:{code}",
              "sort": "record_date", "page[size]": 10000}
    r = requests.get(URL, params=params, headers={"User-Agent": USER_AGENT}, timeout=60)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["data"])
    if df.empty:
        raise RuntimeError(f"fiscaldata: no marketable rows for class {code!r}")
    df = pd.DataFrame({"date": pd.to_datetime(df.record_date), "value": pd.to_numeric(df.total_mil_amt) / 1e6})
    df = df.dropna().sort_values("date").reset_index(drop=True)
    meta = {"title": f"Marketable Treasury debt outstanding: {code}", "units": "USD trillions", "frequency": "Monthly",
            "source_name": "US Treasury, Monthly Statement of the Public Debt", "url": URL}
    return df, meta
