"""<Question this story answers>.

Compute every number shown on the chart here, so a refresh keeps it true.
"""
from __future__ import annotations

from macro_insights import sources
from macro_insights.config import BRAND
from macro_insights.transforms import fmt_month, fmt_pct, mma, yoy

# Rules / thresholds as named constants (they go in the footnote)
THRESHOLD = 0


def build(refresh: bool = False) -> dict:
    s = sources.series("fred", "DGS10", refresh)
    last = s.index[-1]

    def pts(x):
        return [[d.strftime("%Y-%m-%d"), round(float(v), 3)] for d, v in x.dropna().items()]

    return {
        "meta": {
            "kicker": ["REGION", "TOPIC"],
            "headline": "Headline states the claim",
            "accent": "in an italic accent.",
            "subtitle": "Exactly what is measured, units, transform",
            "footnote": [f"Source: FRED ({s.name}), {fmt_month(s.index[0])}–{fmt_month(last)}.",
                         "Method / definitions / rules."],
            "handle": BRAND,
            "facts": {"latest": fmt_month(last), "value": round(float(s.iloc[-1]), 2)},
        },
        "chart": {
            "type": "line",
            "y": {"unit": "%", "ticks": [0, 2, 4, 6], "domain": [0, 6], "format": "plain"},
            "series": [{"id": "main", "label": "Series", "color": "plum", "width": 2.75, "data": pts(s),
                        "end": {"text": f"{s.iloc[-1]:.2f}%", "pill": True}}],
            "bands": [],
            "notes": [],
        },
        "table": [{"date": d.date(), "value": v} for d, v in s.items()],
    }
