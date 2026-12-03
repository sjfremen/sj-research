"""Parquet cache for raw series, queryable with DuckDB.

Layout: data/raw/<source>/<code>.parquet, each with columns
[date, value, source, code] plus a sidecar <code>.meta.json (title, units, url, fetched_at).
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Callable

import duckdb
import pandas as pd

from .config import CACHE_TTL_HOURS, RAW_DIR


def _safe(code: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", code)


def path_for(source: str, code: str) -> Path:
    return RAW_DIR / source / f"{_safe(code)}.parquet"


def load(source: str, code: str) -> tuple[pd.DataFrame, dict] | None:
    p = path_for(source, code)
    if not p.exists():
        return None
    meta_p = p.with_suffix(".meta.json")
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    return pd.read_parquet(p), meta


def save(source: str, code: str, df: pd.DataFrame, meta: dict) -> None:
    p = path_for(source, code)
    p.parent.mkdir(parents=True, exist_ok=True)
    out = df.copy()  # [date, value] plus any extra columns (e.g. OHLCV)
    out["source"], out["code"] = source, code
    out.to_parquet(p, index=False)
    meta = {**meta, "source": source, "code": code, "fetched_at": time.time()}
    p.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2, default=str))


def is_fresh(source: str, code: str) -> bool:
    p = path_for(source, code)
    if not p.exists():
        return False
    ttl = CACHE_TTL_HOURS.get(source, CACHE_TTL_HOURS["default"]) * 3600
    return (time.time() - p.stat().st_mtime) < ttl


def cached(source: str, code: str, fetcher: Callable[[], tuple[pd.DataFrame, dict]],
           refresh: bool = False) -> tuple[pd.DataFrame, dict]:
    """Return cached series if fresh, else fetch, save and return it.

    If the fetch fails but a stale copy exists, fall back to the stale copy.
    """
    if not refresh and is_fresh(source, code):
        hit = load(source, code)
        if hit is not None:
            return hit
    try:
        df, meta = fetcher()
    except Exception as exc:  # network/API failure: use stale copy if we have one
        hit = load(source, code)
        if hit is None:
            raise
        print(f"[cache] {source}:{code} fetch failed ({exc}); using stale copy")
        return hit
    save(source, code, df, meta)
    return load(source, code)  # type: ignore[return-value]


def sql(query: str) -> pd.DataFrame:
    """Run SQL over every cached series. Table `raw` = union of all parquet files.

    Example: sql("select code, max(date) from raw group by code")
    """
    con = duckdb.connect()
    files = list(RAW_DIR.glob("*/*.parquet"))
    if not files:
        raise RuntimeError("cache is empty: fetch something first")
    con.execute(f"create view raw as select * from read_parquet('{RAW_DIR}/*/*.parquet', union_by_name=true)")
    return con.execute(query).df()
