"""Paths and settings. Secrets come from environment / .env (never committed)."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
OUTPUT_DIR = ROOT / "output"
STORIES_DIR = ROOT / "stories"
RENDER_DIR = ROOT / "render"
FACTS_FILE = ROOT / "facts.yaml"

BRAND = "SJ Research"  # footer wordmark next to the SJ logo
USER_AGENT = "macro-insights/0.1 (research; python-requests)"

FRED_API_KEY = os.getenv("FRED_API_KEY")

# Default cache lifetime per source, hours. Monthly official data rarely changes intraday.
CACHE_TTL_HOURS = {"default": 12, "singstat": 24, "fred": 12, "dbnomics": 24, "coinbase": 6, "ssga": 12, "fiscaldata": 24, "zillow": 24}
