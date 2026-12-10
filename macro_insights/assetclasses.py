"""Calendar-year returns for a fixed set of asset classes, from free sources only.

Used by the asset-class-heatmap story.
- Equity / gold: SPDR ETF NAV (State Street), split-adjusted. PRICE return: distributions
  are not added back (understates total return by roughly the yield).
- Nasdaq-100: FRED NASDAQ100 (price index).
- 10y Treasury: total return modelled from FRED DGS10 (hold a par 10y bond for a day at yesterday's
  yield, reprice at today's yield, plus a day's coupon).
- Cash: FRED DTB3 (3-month T-bill), accrued daily on actual/360.
- Bitcoin: Coinbase BTC-USD daily close (UTC).
- US housing: Zillow Home Value Index, United States (typical home, smoothed, seasonally adjusted, monthly, ~1-month lag;
  price only, no rent). Chosen over Case-Shiller (CSUSHPISA), which runs a month behind; the two agree closely.
  Lagged assets keep their own latest month; everything else is cut at one common date (see common_cutoff).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import sources

# key, short label, long label, group. CORE = the original set; EXTRA = added from Timmer's asset list.
CORE = [
    ("btc", "Bitcoin", "Bitcoin", "crypto"),
    ("ndx", "Nasdaq", "Nasdaq-100", "us"),
    ("spy", "S&P 500", "US large caps (S&P 500)", "us"),
    ("disc", "Discretionary", "US consumer discretionary", "us"),
    ("energy", "Energy", "US energy stocks", "us"),
    ("small", "Small cap", "US small caps", "us"),  # SPSM: Russell 2000 to Oct 2017, SSGA Small Cap index to 2020, S&P 600 since
    ("dev", "Dev ex-US", "Developed ex-US stocks", "intl"),
    ("em", "EM", "Emerging-market stocks", "intl"),
    ("gold", "Gold", "Gold", "real"),
    ("house", "Housing", "US housing", "real"),
    ("ust", "Treasury", "10-year Treasury", "safe"),
    ("cash", "Cash", "3-month T-bills", "safe"),
]
EXTRA = [
    ("china", "China", "China stocks", "intl"),
    ("ust30", "30y Treasury", "Long Treasuries (30-year)", "safe"),
    ("6040", "60/40", "US 60/40 portfolio", "us"),
    ("usd", "Dollar", "US dollar (broad index)", "safe"),
    ("oil", "Oil", "Oil (WTI)", "real"),
]
ASSETS = CORE + EXTRA
UNSIZED = {"6040", "usd", "oil"}  # a portfolio, a currency and a commodity price: no market size
GROUPS = {  # colour per group (theme names)
    "crypto": ("ink", "Bitcoin"),
    "us": ("plum", "US stocks"),
    "intl": ("rose", "International stocks"),
    "real": ("ochre", "Gold & housing"),
    "safe": ("teal", "Treasuries & cash"),
}
SPDR = {"spy": "SPY", "disc": "XLY", "energy": "XLE", "small": "SPSM", "dev": "SPDW", "em": "SPEM", "gold": "GLD", "china": "GXC"}
LAGGED = {"house", "oil", "usd"}  # published late (housing monthly; FRED WTI spot lags a few days; Fed broad dollar index weekly): not used to set the common cut-off date
MAX_DAILY_MOVE = 0.25  # guard: any bigger daily move in a fund series means a missed split / bad print


def _par_price(c: float, y: float, n: int = 20) -> float:
    k = np.arange(1, n + 1)
    return float((c / 2 * 100 / (1 + y / 2) ** k).sum() + 100 / (1 + y / 2) ** n)


def treasury_tr(yld: pd.Series, years: int = 10) -> pd.Series:
    """Index of modelled constant-maturity Treasury total return from a yield series in %."""
    y = yld.dropna() / 100
    days = y.index.to_series().diff().dt.days
    n = years * 2
    r = [_par_price(y0, y1, n) / 100 - 1 + y0 * d / 365 for y0, y1, d in zip(y.shift(1).iloc[1:], y.iloc[1:], days.iloc[1:])]
    return pd.Series(np.cumprod(1 + np.array(r)), index=y.index[1:])


def sixty_forty(stk: pd.Series, bnd: pd.Series, w: float = 0.6) -> pd.Series:
    """60/40 index, rebalanced at each month start; weights drift within the month."""
    d = pd.concat([stk.rename("s"), bnd.rename("b")], axis=1, join="inner").dropna()
    # Reset to 60/40 at the previous month's close; each month's returns compound from there.
    r = d.pct_change().fillna(0)
    rebased, v = [], 1.0
    for _, m in r.groupby([r.index.year, r.index.month]):
        gs, gb = (1 + m.s).cumprod(), (1 + m.b).cumprod()
        path = v * (w * gs + (1 - w) * gb)
        rebased.append(path)
        v = path.iloc[-1]
    return pd.concat(rebased)


def cash_tr(tb: pd.Series) -> pd.Series:
    y = tb.dropna() / 100
    return (1 + y.shift(1) * y.index.to_series().diff().dt.days / 360).iloc[1:].cumprod()


def levels(refresh: bool = False, start: str = "2014-12-01") -> tuple[dict[str, pd.Series], dict]:
    lv, info = {}, {"splits": {}}
    for k, t in SPDR.items():
        df, meta = sources.get("ssga", t, refresh)
        s = df.set_index("date")["value"]
        s = s[(s > 0) & (s.index >= start)]
        assert s.pct_change().abs().max() < MAX_DAILY_MOVE, f"{t}: daily move > {MAX_DAILY_MOVE:.0%}, check splits"
        lv[k] = s
        if meta.get("splits"):
            info["splits"][t] = meta["splits"]
    lv["ndx"] = sources.series("fred", "NASDAQ100", refresh)
    lv["ust"] = treasury_tr(sources.series("fred", "DGS10", refresh))
    lv["cash"] = cash_tr(sources.series("fred", "DTB3", refresh))
    df, _ = sources.get("coinbase", "BTC-USD/86400/2015-01-01", refresh)
    lv["btc"] = df.set_index("date")["close"]
    lv["house"] = sources.series("zillow", "United States", refresh)  # seasonally adjusted: fair for a part-year
    lv["ust30"] = treasury_tr(sources.series("fred", "DGS30", refresh), years=30)
    lv["usd"] = sources.series("fred", "DTWEXBGS", refresh)
    lv["oil"] = sources.series("fred", "DCOILWTICO", refresh)
    lv["6040"] = sixty_forty(lv["spy"], lv["ust"])
    lv = {k: v[v.index >= start] for k, v in lv.items()}
    return lv, info


def common_cutoff(lv: dict[str, pd.Series]) -> tuple[dict[str, pd.Series], pd.Timestamp]:
    """Cut every daily series at the earliest of their latest dates; lagged (monthly) series keep theirs."""
    last = min(s.index[-1] for k, s in lv.items() if k not in LAGGED)
    return {k: s[s.index <= last] for k, s in lv.items()}, last  # lagged series keep their own (earlier) end


def yearly(lv: dict[str, pd.Series], first: int, last: int, assets: list = ASSETS) -> pd.DataFrame:
    """% return per calendar year (rows = years, cols = asset keys); the last year runs to date."""
    out = {}
    for k, s in ((a[0], lv[a[0]]) for a in assets):
        ye = s.groupby(s.index.year).last()
        out[k] = (ye / ye.shift(1) - 1) * 100
    return pd.DataFrame(out).loc[first:last, [a[0] for a in assets]]


def annualised(lv: dict[str, pd.Series], first: int) -> dict[str, float]:
    """Annualised % return from the end of (first-1) to each series' latest point."""
    res = {}
    for k, s in lv.items():
        base = s[s.index.year == first - 1]
        t0, p0 = base.index[-1], base.iloc[-1]
        yrs = (s.index[-1] - t0).days / 365.25
        res[k] = ((s.iloc[-1] / p0) ** (1 / yrs) - 1) * 100
    return res


BTC_HALVING_2024 = (pd.Timestamp("2024-04-20"), 19_687_500.0, 450.0)  # date, supply then, BTC issued per day after


def btc_supply(t: pd.Timestamp) -> float:
    """Approximate BTC supply from the issuance schedule (3.125 BTC x ~144 blocks a day since the 2024 halving)."""
    d0, s0, per_day = BTC_HALVING_2024
    assert t < pd.Timestamp("2028-03-01"), "past the next halving: update BTC_HALVING_2024"
    return s0 + per_day * (t - d0).days


def sizes(lv: dict[str, pd.Series], anchors: dict, refresh: bool = False) -> dict[str, dict]:
    """Market size in USD trillions now, per asset key: {usd_tn, how}. Anchors from a story's facts.yaml."""
    def growth(k: str, since: str) -> float:  # price move from an anchor date (or a year's average) to now
        s = lv[k]
        base = s[s.index.year == int(since[4:])].mean() if since.startswith("avg:") else s[s.index <= pd.Timestamp(since)].iloc[-1]
        return float(s.iloc[-1] / base)

    out = {}
    for k, a in anchors.items():
        date = str(a["date"])
        if "share_of" in a:  # a share of another asset's size on that date, then rolled forward by its own price
            parent = anchors[a["share_of"]]
            parent_then = parent["usd_tn"] * growth(a["share_of"], str(parent["date"])) / growth(a["share_of"], date)
            out[k] = {"usd_tn": parent_then * a["share"] * growth(k, date), "how": a["note"]}
        else:
            out[k] = {"usd_tn": a["usd_tn"] * growth(k, date), "how": a["note"]}
    bills = sources.series("fiscaldata", "Bills", refresh)
    coupons = sum(sources.series("fiscaldata", c, refresh) for c in
                  ("Notes", "Treasury Inflation-Protected Securities", "Floating Rate Notes"))
    out["cash"] = {"usd_tn": float(bills.iloc[-1]), "how": f"T-bills outstanding {bills.index[-1]:%b %Y} (US Treasury)"}
    out["ust"] = {"usd_tn": float(coupons.dropna().iloc[-1]), "how": f"Marketable notes, TIPS, FRNs {coupons.dropna().index[-1]:%b %Y} (US Treasury)"}
    bonds = sources.series("fiscaldata", "Bonds", refresh)
    out["ust30"] = {"usd_tn": float(bonds.iloc[-1]), "how": f"Marketable bonds (20/30-year) {bonds.index[-1]:%b %Y} (US Treasury)"}
    z1 = sources.series("fred", "BOGZ1FL155035015Q", refresh) / 1e6  # USD tn; FRED dates quarters by their start
    q_end = z1.index[-1] + pd.offsets.QuarterEnd(0)
    hs = lv["house"]
    out["house"] = {"usd_tn": float(z1.iloc[-1] * hs.iloc[-1] / hs[hs.index <= q_end].iloc[-1]),
                    "how": f"Owner-occupied real estate {q_end:%b %Y} (Fed Z.1), rolled forward by the Zillow index"}
    t = lv["btc"].index[-1]
    out["btc"] = {"usd_tn": btc_supply(t) * lv["btc"].iloc[-1] / 1e12, "how": "Supply (issuance schedule) x price"}
    return out
