"""Pure analysis helpers. All take/return date-indexed pd.Series. See context/recipes.md."""
from __future__ import annotations

import pandas as pd

PERIODS_PER_YEAR = {"D": 252, "B": 252, "W": 52, "M": 12, "ME": 12, "Q": 4, "QE": 4}


def _ppy(s: pd.Series) -> int:
    freq = pd.infer_freq(s.index[-12:]) or "ME"
    return PERIODS_PER_YEAR.get(freq.split("-")[0], 12)


def mma(s: pd.Series, n: int = 3) -> pd.Series:
    """n-period moving average (3-month average for monthly data)."""
    return s.rolling(n, min_periods=n).mean()


def yoy(s: pd.Series, periods: int | None = None) -> pd.Series:
    """% change on a year earlier.

    Monthly/quarterly data are matched by date, so a missing observation (e.g. CPI Oct 2025, never
    collected) gives NaN rather than silently turning a 12-month change into a 13-month one.
    """
    if periods is None and _ppy(s) in (12, 4):
        base = s.reindex(s.index - pd.DateOffset(years=1))
        base.index = s.index
        return (s / base - 1) * 100
    return (s / s.shift(periods or _ppy(s)) - 1) * 100


def rebase(s: pd.Series, at: str | pd.Timestamp, to: float = 100.0) -> pd.Series:
    """Index so that the value at (or nearest before) `at` equals `to`."""
    base = s.loc[:pd.Timestamp(at)].dropna().iloc[-1]
    return s / base * to


def zscore(s: pd.Series, window: int | None = None) -> pd.Series:
    if window:
        r = s.rolling(window, min_periods=window)
        return (s - r.mean()) / r.std()
    return (s - s.mean()) / s.std()


def pct_rank(s: pd.Series) -> float:
    """Percentile (0-100) of the latest value within the full history."""
    s = s.dropna()
    return float((s <= s.iloc[-1]).mean() * 100)


def episodes(mask: pd.Series, min_len: int = 1, merge_gap: int = 0) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Contiguous runs where mask is True -> [(start, end)], optionally merging runs
    separated by <= merge_gap False periods and dropping runs shorter than min_len."""
    mask = mask.fillna(False).astype(bool)
    runs, start, prev, length = [], None, None, 0
    for t, v in mask.items():
        if v and start is None:
            start, length = t, 0
        if v:
            prev, length = t, length + 1
        elif start is not None:
            runs.append([start, prev, length])
            start = None
    if start is not None:
        runs.append([start, prev, length])
    if merge_gap and runs:
        idx = list(mask.index)
        merged = [runs[0]]
        for r in runs[1:]:
            gap = idx.index(r[0]) - idx.index(merged[-1][1]) - 1
            if gap <= merge_gap:
                merged[-1][1], merged[-1][2] = r[1], merged[-1][2] + r[2]
            else:
                merged.append(r)
        runs = merged
    return [(a, b) for a, b, n in runs if n >= min_len]


def last_time(mask: pd.Series, before: pd.Timestamp | None = None) -> pd.Timestamp | None:
    """Most recent date where mask is True (strictly before `before` if given)."""
    m = mask.fillna(False).astype(bool)
    if before is not None:
        m = m.loc[:before - pd.Timedelta(days=1)]
    hits = m[m]
    return hits.index[-1] if len(hits) else None


def distinct_extremes(s: pd.Series, sep: str = "7D", threshold: float | None = None,
                      n: int | None = None, lowest: bool = True) -> pd.Series:
    """Worst values that are at least `sep` apart (one per event), e.g. crash days.

    Greedy: take the most extreme point, drop everything within `sep` of it, repeat.
    `threshold` keeps only values <= threshold (or >= if lowest=False). Returns a date-sorted Series.
    """
    s = s.dropna()
    if threshold is not None:
        s = s[s <= threshold] if lowest else s[s >= threshold]
    gap = pd.Timedelta(sep)
    picked: list[pd.Timestamp] = []
    for t in s.sort_values(ascending=lowest).index:
        if all(abs(t - p) > gap for p in picked):
            picked.append(t)
            if n and len(picked) == n:
                break
    return s.loc[sorted(picked)]


def fmt_pct(x: float, signed: bool = True, dp: int = 0) -> str:
    """+43%, -24%; uses a true minus sign."""
    s = f"{x:+.{dp}f}%" if signed else f"{x:.{dp}f}%"
    return s.replace("-", "−")


def fmt_month(t: pd.Timestamp) -> str:
    return t.strftime("%b %Y")
