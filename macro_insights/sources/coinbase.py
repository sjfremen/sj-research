"""Coinbase Exchange public candles. No key.

Code = "<product>/<granularity seconds>[/<start YYYY-MM-DD>]", e.g. "BTC-USD/3600/2016-01-01".
Granularity: 60, 300, 900, 3600, 21600, 86400. BTC-USD history starts 2015.
Returns value = close plus open/high/low/volume columns. Dates are UTC, tz-naive.
"""
from __future__ import annotations

import time

import pandas as pd
import requests

from ..config import USER_AGENT

API = "https://api.exchange.coinbase.com/products/{product}/candles"
MAX_CANDLES = 300


def fetch(code: str) -> tuple[pd.DataFrame, dict]:
    parts = code.split("/")
    product, gran = parts[0], int(parts[1])
    start = pd.Timestamp(parts[2] if len(parts) > 2 else "2015-01-01")
    end = pd.Timestamp.now(tz="UTC").tz_localize(None).floor(f"{gran}s")
    step = pd.Timedelta(seconds=gran * MAX_CANDLES)

    rows, t, session = [], start, requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    while t < end:
        t2 = min(t + step, end)
        for attempt in range(5):
            r = session.get(API.format(product=product),
                            params={"granularity": gran, "start": t.isoformat() + "Z", "end": t2.isoformat() + "Z"},
                            timeout=30)
            if r.status_code == 429:  # public rate limit ~10 req/s
                time.sleep(1 + attempt)
                continue
            r.raise_for_status()
            rows += r.json()
            break
        else:
            raise RuntimeError(f"Coinbase rate limit persisted at {t}")
        t = t2
        time.sleep(0.12)

    df = pd.DataFrame(rows, columns=["ts", "low", "high", "open", "close", "volume"])
    df["date"] = pd.to_datetime(df["ts"], unit="s")
    df = (df.drop(columns="ts").drop_duplicates("date").sort_values("date").reset_index(drop=True))
    df["value"] = df["close"]
    meta = {"title": f"{product} close ({gran}s candles)", "units": product.split("-")[1],
            "frequency": f"{gran}s", "source_name": "Coinbase Exchange",
            "url": f"https://api.exchange.coinbase.com/products/{product}/candles",
            "columns": ["open", "high", "low", "close", "volume"]}
    return df[["date", "value", "open", "high", "low", "close", "volume"]], meta
