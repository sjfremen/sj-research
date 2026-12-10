"""State Street SPDR ETFs: daily NAV history from the issuer's public spreadsheet (no key).

Code = ticker, e.g. "SPY", "GLD", "SPDW". value = NAV per share (price return: distributions
are NOT added back, so returns understate total return by roughly the fund's yield).
Extra columns: shares (shares outstanding), tna (total net assets, USD).
"""
from __future__ import annotations

import io

import pandas as pd
import requests

from ..config import USER_AGENT

URL = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{t}.xlsx"


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    url = URL.format(t=code.lower())
    r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=60)
    r.raise_for_status()
    if not r.content.startswith(b"PK"):
        raise RuntimeError(f"SSGA returned no spreadsheet for {code} (unknown ticker?)")
    raw = pd.read_excel(io.BytesIO(r.content), header=None)
    name = str(raw.iloc[0, 1]).strip()
    head = raw.index[raw[0].astype(str).str.strip() == "Date"][0]
    df = raw.iloc[head + 1:, :4].copy()
    df.columns = ["date", "value", "shares", "tna"]
    df["date"] = pd.to_datetime(df["date"], format="%d-%b-%Y", errors="coerce")
    for c in ("value", "shares", "tna"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["date", "value"]).sort_values("date").drop_duplicates("date").reset_index(drop=True)
    df, splits = _split_adjust(df)
    meta = {"title": name, "units": "USD NAV per share, split-adjusted", "frequency": "Daily",
            "source_name": "State Street SPDR", "url": url, "splits": splits}
    return df, meta


def _split_adjust(df: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """The file's NAV is NOT split-adjusted. A split shows as NAV jumping by ~k while shares outstanding
    move by ~1/k the same day. Scale everything before such a day so returns are continuous."""
    r = df["value"] / df["value"].shift(1)
    s = df["shares"] / df["shares"].shift(1)
    splits = []
    for i in df.index[1:]:
        if (r[i] < 0.75 or r[i] > 1.33) and pd.notna(s[i]) and abs(r[i] * s[i] - 1) < 0.15:
            k = 1 / r[i]
            k = round(k) if k >= 1 else 1 / round(1 / k)  # snap to an integer split ratio
            df.loc[: i - 1, "value"] = df.loc[: i - 1, "value"] / k
            splits.append([df.at[i, "date"].strftime("%Y-%m-%d"), k])
    return df, splits
