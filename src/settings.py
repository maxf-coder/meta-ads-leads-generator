"""Project settings: paths, processing knobs and the Apify Actor inputs."""

import json
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _flag(name: str) -> bool:
    return _env(name).lower() in {"1", "true", "yes", "on"}


def _urls() -> list[str]:
    """APIFY_START_URLS as a JSON array, or a single plain URL."""
    raw = _env("APIFY_START_URLS")
    if not raw:
        return []
    urls = json.loads(raw) if raw.startswith("[") else [raw]
    return [url.strip() for url in urls if url.strip()]


# Paths
DATA_DIR = ROOT_DIR / _env("DATA_DIR", "data")
RAW_DATA_FILE = DATA_DIR / _env("RAW_DATA_FILE", "raw_data.csv")
CLEAN_DATA_FILE = DATA_DIR / _env("CLEAN_DATA_FILE", "clean_data.csv")
PAGES_FILE = DATA_DIR / _env("PAGES_FILE", "pages.csv")
URLS_FILE = DATA_DIR / _env("URLS_FILE", "urls.txt")
TODO_FILE = DATA_DIR / _env("TODO_FILE", "todo.csv")
PAGES_VIEW_FILE = DATA_DIR / _env("PAGES_VIEW_FILE", "pages_view.csv")
RESULTS_FILE = DATA_DIR / _env("RESULTS_FILE", "results.csv")

# utf-8-sig keeps Excel happy with non-ASCII text; pandas reads it back fine.
CSV_ENCODING = "utf-8-sig"

# Processing
CARDS_COUNT = int(_env("CARDS_COUNT", "6"))
EXTRA_LINKS_COUNT = int(_env("EXTRA_LINKS_COUNT", "3"))
LIKES_THRESHOLD = int(_env("LIKES_THRESHOLD", "20000"))

# Apify
APIFY_TOKEN = _env("APIFY_TOKEN")
APIFY_PAGES_TOKEN = _env("APIFY_PAGES_TOKEN") or APIFY_TOKEN
APIFY_ACTOR_ID = _env("APIFY_ACTOR_ID", "apify/facebook-ads-scraper")
APIFY_PAGES_ACTOR_ID = _env("APIFY_PAGES_ACTOR_ID", "4Hv5RhChiaDk6iwad")

ADS_INPUT = {
    "startUrls": [{"url": url} for url in _urls()],
    "onlyTotal": _flag("APIFY_ONLY_TOTAL"),
    "includeAboutPage": _flag("APIFY_INCLUDE_ABOUT_PAGE"),
    "isDetailsPerAd": _flag("APIFY_IS_DETAILS_PER_AD"),
    "activeStatus": _env("APIFY_ACTIVE_STATUS"),
    "sorting": _env("APIFY_SORTING"),
    "onlyAdsNewerThan": _env("APIFY_ONLY_ADS_NEWER_THAN") or None,
    "onlyAdsOlderThan": _env("APIFY_ONLY_ADS_OLDER_THAN") or None,
    "enrichWithEcommerceData": _flag("APIFY_ENRICH_WITH_ECOMMERCE_DATA"),
    "resultsLimit": int(_env("APIFY_RESULTS_LIMIT") or 0) or None,
}


def build_run_input() -> dict:
    """The ads Actor input, leaving out options that are not set."""
    if not ADS_INPUT["startUrls"]:
        raise ValueError(
            "APIFY_START_URLS is not set. Add it to .env as a JSON array of URLs."
        )
    return {key: value for key, value in ADS_INPUT.items() if value is not None}
