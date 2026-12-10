"""Source connectors. Each module exposes `fetch(code, refresh=False) -> (df, meta)`.

df has columns [date, value]: date is the period end (tz-naive pandas Timestamp),
sorted ascending, NaNs dropped. meta has at least: title, units, url, source_name.

Use `get("singstat", "M450981/1.3")` for the cached path.
"""
from __future__ import annotations

import importlib

import pandas as pd

from .. import cache

SOURCES = ("singstat", "fred", "dbnomics", "coinbase", "ssga", "fiscaldata", "zillow")


def get(source: str, code: str, refresh: bool = False) -> tuple[pd.DataFrame, dict]:
    if source not in SOURCES:
        raise ValueError(f"unknown source {source!r}; known: {SOURCES}")
    mod = importlib.import_module(f".{source}", __name__)
    return cache.cached(source, code, lambda: mod.fetch(code), refresh=refresh)


def series(source: str, code: str, refresh: bool = False) -> pd.Series:
    """Convenience: the cached series as a date-indexed pd.Series."""
    df, meta = get(source, code, refresh)
    s = df.set_index("date")["value"].astype(float)
    s.name = meta.get("title", code)
    s.attrs = meta
    return s
