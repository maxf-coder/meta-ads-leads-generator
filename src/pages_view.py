"""Scrape the shortlisted Facebook pages and store their details as data/pages_view.csv."""

from pathlib import Path

from src import settings
from src.apify_runner import run_actor


def _read_urls() -> list[str]:
    if not settings.URLS_FILE.exists():
        raise RuntimeError(
            f"{settings.URLS_FILE} not found. Run the select step first (python -m src.select)."
        )
    lines = settings.URLS_FILE.read_text(encoding="utf-8").splitlines()
    return list(dict.fromkeys(url.strip() for url in lines if url.strip()))


def scrape_pages_view() -> Path:
    """Run the pages Actor on the shortlist and write ``settings.PAGES_VIEW_FILE``."""
    urls = _read_urls()
    if not urls:
        raise RuntimeError(
            f"{settings.URLS_FILE} is empty. Run the select step first (python -m src.select)."
        )

    df = run_actor(
        settings.APIFY_PAGES_ACTOR_ID,
        {"startUrls": [{"url": url} for url in urls]},
        settings.APIFY_PAGES_TOKEN,
        "APIFY_PAGES_TOKEN",
    )

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.PAGES_VIEW_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.PAGES_VIEW_FILE


if __name__ == "__main__":
    print(f"Wrote {scrape_pages_view()}")
