"""How expensive are capital and energy now, together, against their history?

Three panels on one time axis:
  1. Cost of capital: real 10-year yield (10y Treasury minus trailing 12-month core CPI inflation), nominal 10y for context.
  2. Cost of energy: PPI fuels, related products and power, deflated by CPI, 1990–2019 average = 100.
  (Tested PCE instead, 2026-12-10: same conclusion, highest since May 2011; CPI kept as the familiar measure.)
  3. Combined: average of the two series' percentile ranks over all months since START (0–100).
Monthly; every number is computed here.
"""
from __future__ import annotations

import pandas as pd

from macro_insights import sources
from macro_insights.config import BRAND

START = "1958-01-01"           # core CPI starts 1957, so its 12-month change starts 1958
BASE = ("1990-01-01", "2019-12-01")  # energy index base period = 100
PEAK_WINDOWS = [("1979-01-01", "1986-12-01"), ("2006-01-01", "2013-12-01")]  # early-80s high; 2007–11 run


def monthly(code: str, refresh: bool) -> pd.Series:
    return sources.series("fred", code, refresh).resample("MS").mean()


def fill_one_gap(s: pd.Series, start, end) -> tuple[pd.Series, list]:
    """Fill at most one missing month (e.g. a price survey not collected); report which."""
    gaps = list(s.loc[start:end][s.loc[start:end].isna()].index)
    assert len(gaps) <= 1, f"unexpected gaps: {gaps}"
    return s.interpolate(limit=1, limit_area="inside"), gaps


def build(refresh: bool = False) -> dict:
    gs10, core, deflator, ppi = (monthly(c, refresh) for c in ("GS10", "CPILFESL", "CPIAUCSL", "PPIENG"))
    end = min(s.dropna().index[-1] for s in (gs10, core, deflator, ppi))
    idx = pd.date_range(START, end, freq="MS")
    core, gaps = fill_one_gap(core, "1957-01-01", end)
    deflator, gaps2 = fill_one_gap(deflator, "1957-01-01", end)
    gaps = sorted(set(gaps) | set(gaps2))

    core_yoy = (core / core.reindex(core.index - pd.DateOffset(years=1)).set_axis(core.index) - 1) * 100
    nominal = gs10.reindex(idx)
    real = (gs10 - core_yoy).reindex(idx)
    energy_real = (ppi / deflator).reindex(idx)
    energy = energy_real / energy_real.loc[BASE[0]:BASE[1]].mean() * 100
    for n, s in (("nominal", nominal), ("real", real), ("energy", energy)):
        assert s.notna().all(), f"{n} has gaps"

    rank_cap = real.rank(pct=True) * 100
    rank_en = energy.rank(pct=True) * 100
    combined = (rank_cap + rank_en) / 2
    now = float(combined.iloc[-1])
    combined_rank = float((combined.iloc[:-1] < now).mean() * 100)
    above = combined.iloc[:-6][combined.iloc[:-6] >= now]  # ignore the run-up into the latest month
    last_higher = above.index[-1]
    peaks = [(combined.loc[a:b].idxmax(), float(combined.loc[a:b].max())) for a, b in PEAK_WINDOWS]
    assert all(p > now for _, p in peaks), "a labelled peak is below today's level; relabel"

    # Rate of change: 12-month change in the combined index, split into each half's contribution
    # (change in its rank ÷ 2), so the two parts add up to the combined change on one scale.
    chg = combined.diff(12)
    con_cap, con_en = rank_cap.diff(12) / 2, rank_en.diff(12) / 2
    chg_now = float(chg.iloc[-1])
    chg_rank = float((chg.iloc[:-1].dropna() < chg_now).mean() * 100)
    fast, episodes = chg.iloc[:-12][chg.iloc[:-12] >= chg_now], []  # earlier surges at least as fast as today's
    for t_ in fast.index:
        if not episodes or (t_ - episodes[-1][0]).days > 540:
            episodes.append([t_, t_])
        else:
            episodes[-1][1] = t_
    surges = [(chg.loc[a_:b_].idxmax(), float(chg.loc[a_:b_].max())) for a_, b_ in episodes]
    assert 1 <= len(surges) <= 6, f"{len(surges)} earlier surges; relabel"

    # Scales guard
    assert real.min() > -7 and nominal.max() < 16.5, "capital panel y-domain"
    assert energy.max() < 260 and energy.min() > 20, "energy panel y-domain"
    assert chg.max() < 50 and chg.min() > -45, "change panel y-domain"

    def pts(s):
        return [[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in s.items()]

    x = {"ticks": [f"{y}-01-01" for y in range(1960, end.year + 1, 10)], "format": "year",
         "domain": [idx[0].strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")]}
    common = {"x": x, "marginLeft": 52, "marginRight": 200}

    capital = {
        **common, "title": "Cost of capital", "sub": "10-year Treasury yield, %",
        "y": {"unit": "%", "ticks": [-5, 0, 5, 10, 15], "domain": [-7, 16.5], "format": "plain", "ref": 0},
        "series": [
            {"id": "nominal", "label": "Nominal", "color": "context", "width": 1.5, "data": pts(nominal),
             "end": {"text": f"Nominal {nominal.iloc[-1]:.1f}%"}},
            {"id": "real", "label": "Real", "color": "plum", "width": 2.5, "data": pts(real),
             "end": {"text": f"Real {real.iloc[-1]:.1f}%", "pill": True}},
        ],
    }
    energy_p = {
        **common, "title": "Cost of energy", "sub": f"producer prices of fuel and power ÷ CPI, {BASE[0][:4]}–{BASE[1][:4]} = 100",
        "y": {"ticks": [50, 100, 150, 200, 250], "domain": [20, 260], "format": "plain", "ref": 100},
        "series": [{"id": "energy", "label": "Energy", "color": "ochre", "width": 2.5, "data": pts(energy),
                    "end": {"text": f"{energy.iloc[-1]:.0f}", "pill": True}}],
    }
    comb_p = {
        **common, "title": "Combined", "sub": f"average of the two ranks vs all months since {idx[0].year}, 0–100",
        "y": {"ticks": [0, 25, 50, 75, 100], "domain": [0, 100], "format": "plain", "ref": 50},
        "series": [{"id": "combined", "label": "Combined", "color": "teal", "width": 2.5, "data": pts(combined),
                    "end": {"text": f"{now:.0f}", "pill": True}}],
        "notes": [{"at": [t.strftime("%Y-%m-%d"), round(v, 1)], "pos": [t.strftime("%Y-%m-%d"), min(99, round(v, 1) + 9)],
                   "text": [f"{t:%Y}"], "anchor": "middle", "valign": "bottom"} for t, v in peaks],
    }

    change_p = {
        **common, "title": "12-month change", "sub": f"combined index, points · latest: energy {con_en.iloc[-1]:+.0f}, capital {con_cap.iloc[-1]:+.0f}".replace("+-", "−"),
        "y": {"ticks": [-40, -20, 0, 20, 40], "domain": [-45, 58], "format": "signed", "ref": 0},
        "series": [
            {"id": "chg", "label": "12-month change", "color": "rose", "width": 2.5, "data": pts(chg.dropna()),
             "end": {"text": f"{chg_now:+.0f} pts".replace("-", "−"), "pill": True}},
        ],
        "notes": [{"at": [t_.strftime("%Y-%m-%d"), round(v, 1)], "pos": [t_.strftime("%Y-%m-%d"), round(v, 1) + 12],
                   "text": [f"{t_:%Y}"], "anchor": "middle", "valign": "bottom"} for t_, v in surges],
    }

    table = pd.DataFrame({"10y_nominal": nominal, "core_cpi_yoy": core_yoy.reindex(idx).round(2), "10y_real": real.round(2),
                          "energy_index": energy.round(1), "rank_capital": rank_cap.round(1), "rank_energy": rank_en.round(1),
                          "combined": combined.round(1), "combined_12m_change": chg.round(1),
                          "contribution_capital": con_cap.round(1), "contribution_energy": con_en.round(1)})
    table.index.name = "date"

    return {
        "meta": {
            "kicker": ["Macro", "Cost of capital and energy"],
            "headline": f"The cost of capital and energy, {idx[0].year}–{end.year}",
            "subtitle": "Combined index of the US 10-year real rate and producer energy prices deflated by CPI, with each component below",
            "height": 1800,
            "notes": [
                f"Real yield: 10-year Treasury minus core CPI inflation over the prior 12 months. Energy: PPI fuels, related "
                f"products and power, deflated by CPI. Combined: average of each series' percentile rank among all months "
                f"{idx[0]:%b %Y}–{end:%b %Y}." + "".join(f" CPI for {g:%b %Y} was not collected; interpolated." for g in gaps)
            ],
            "source": f"FRED: US Treasury (GS10), BLS (CPILFESL, CPIAUCSL, PPIENG); {idx[0]:%b %Y}–{end:%b %Y}",
            "handle": BRAND,
            "facts": {
                "as_of": str(end.date()),
                "real_10y": round(float(real.iloc[-1]), 2), "nominal_10y": round(float(nominal.iloc[-1]), 2),
                "energy_index": round(float(energy.iloc[-1]), 1),
                "rank_capital": round(float(rank_cap.iloc[-1])), "rank_energy": round(float(rank_en.iloc[-1])),
                "combined": round(now, 1), "combined_rank_pct": round(combined_rank),
                "last_higher_before_run_up": str(last_higher.date()),
                "combined_6m_ago": round(float(combined.iloc[-7]), 1),
                "peaks": {f"{t:%Y-%m}": round(v, 1) for t, v in peaks},
                "change_12m": round(chg_now, 1), "change_12m_rank_pct": round(chg_rank),
                "change_from_capital": round(float(con_cap.iloc[-1]), 1), "change_from_energy": round(float(con_en.iloc[-1]), 1),
                "earlier_surges": {f"{t_:%Y-%m}": round(v, 1) for t_, v in surges},
            },
        },
        "chart": {"type": "panels", "panels": [comb_p, change_p, capital, energy_p], "weights": [1.15, 1, 0.9, 0.9]},
        "table": table.reset_index().to_dict("records"),
    }
