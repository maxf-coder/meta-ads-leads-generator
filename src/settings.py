"""Project settings.

Everything configurable lives here: file locations, how many creative slots are
kept from the raw export, and the Apify Actor input. Values are read from the
environment, optionally via a `.env` file in the project root.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

DATA_DIR = ROOT_DIR / os.getenv("DATA_DIR", "data")
RAW_DATA_FILE = DATA_DIR / os.getenv("RAW_DATA_FILE", "raw_data.csv")
CLEAN_DATA_FILE = DATA_DIR / os.getenv("CLEAN_DATA_FILE", "clean_data.csv")
PAGES_FILE = DATA_DIR / os.getenv("PAGES_FILE", "pages.csv")
URLS_FILE = DATA_DIR / os.getenv("URLS_FILE", "urls.txt")
TODO_FILE = DATA_DIR / os.getenv("TODO_FILE", "todo.csv")
PAGES_VIEW_FILE = DATA_DIR / os.getenv("PAGES_VIEW_FILE", "pages_view.csv")

# utf-8-sig keeps Excel happy with non-ASCII text; pandas reads it back fine.
CSV_ENCODING = "utf-8-sig"


# ---------------------------------------------------------------------------
# Processing
# ---------------------------------------------------------------------------

CARDS_COUNT = int(os.getenv("CARDS_COUNT", "6"))
EXTRA_LINKS_COUNT = int(os.getenv("EXTRA_LINKS_COUNT", "3"))

# Pages with more likes than this are skipped by the shortlist.
LIKES_THRESHOLD = int(os.getenv("LIKES_THRESHOLD", "20000"))


# ---------------------------------------------------------------------------
# Apify
# ---------------------------------------------------------------------------

APIFY_TOKEN = os.getenv("APIFY_TOKEN", "").strip()
APIFY_ACTOR_ID = os.getenv("APIFY_ACTOR_ID", "apify/facebook-ads-scraper")
APIFY_PAGES_ACTOR_ID = os.getenv("APIFY_PAGES_ACTOR_ID", "4Hv5RhChiaDk6iwad")


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


def _env_start_urls() -> list[str]:
    """Read APIFY_START_URLS, a JSON array of URLs (a single URL also works)."""
    raw = os.getenv("APIFY_START_URLS", "").strip()
    if not raw:
        return []

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return [raw]

    if isinstance(parsed, str):
        return [parsed.strip()] if parsed.strip() else []
    if isinstance(parsed, list):
        return [str(url).strip() for url in parsed if str(url).strip()]
    return []


def _env_results_limit() -> int | None:
    """Read APIFY_RESULTS_LIMIT; an empty value means "no limit"."""
    raw = os.getenv("APIFY_RESULTS_LIMIT", "").strip()
    return int(raw) if raw else None


START_URLS = _env_start_urls()
RESULTS_LIMIT = _env_results_limit()

ONLY_TOTAL = _env_bool("APIFY_ONLY_TOTAL")
INCLUDE_ABOUT_PAGE = _env_bool("APIFY_INCLUDE_ABOUT_PAGE")
IS_DETAILS_PER_AD = _env_bool("APIFY_IS_DETAILS_PER_AD")
ENRICH_WITH_ECOMMERCE_DATA = _env_bool("APIFY_ENRICH_WITH_ECOMMERCE_DATA")

ACTIVE_STATUS = os.getenv("APIFY_ACTIVE_STATUS", "").strip()
SORTING = os.getenv("APIFY_SORTING", "").strip()
ONLY_ADS_NEWER_THAN = os.getenv("APIFY_ONLY_ADS_NEWER_THAN", "").strip()
ONLY_ADS_OLDER_THAN = os.getenv("APIFY_ONLY_ADS_OLDER_THAN", "").strip()


def build_run_input() -> dict:
    """Assemble the Actor run input from the settings above."""
    if not START_URLS:
        raise ValueError(
            "APIFY_START_URLS is not set. Add it to .env as a JSON array of "
            "Ad Library or Facebook page URLs."
        )

    run_input = {
        "startUrls": [{"url": url} for url in START_URLS],
        "onlyTotal": ONLY_TOTAL,
        "includeAboutPage": INCLUDE_ABOUT_PAGE,
        "isDetailsPerAd": IS_DETAILS_PER_AD,
        "activeStatus": ACTIVE_STATUS,
        "sorting": SORTING,
        "onlyAdsNewerThan": ONLY_ADS_NEWER_THAN,
        "onlyAdsOlderThan": ONLY_ADS_OLDER_THAN,
        "enrichWithEcommerceData": ENRICH_WITH_ECOMMERCE_DATA,
    }
    if RESULTS_LIMIT is not None:
        run_input["resultsLimit"] = RESULTS_LIMIT
    return run_input
