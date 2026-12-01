"""Scrape the shortlisted Facebook pages and store their details as data/pages_view.csv."""

from pathlib import Path

from src import settings
from src.apify_runner import run_actor


def _read_urls() -> list[str]:
    if not settings.URLS_FILE.exists():
        raise RuntimeError(
            f"{settings.URLS_FILE} not found. Run the select step first "
            "(python -m src.select)."
        )

    lines = settings.URLS_FILE.read_text(encoding="utf-8").splitlines()
    urls = [line.strip() for line in lines if line.strip()]
    return list(dict.fromkeys(urls))


def scrape_pages_view() -> Path:
    """Run the pages Actor on the shortlist and write ``settings.PAGES_VIEW_FILE``."""
    urls = _read_urls()
    if not urls:
        raise RuntimeError(
            f"{settings.URLS_FILE} is empty. Run the select step first "
            "(python -m src.select)."
        )

    run_input = {"startUrls": [{"url": url} for url in urls]}
    df = run_actor(settings.APIFY_PAGES_ACTOR_ID, run_input)

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.PAGES_VIEW_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.PAGES_VIEW_FILE


if __name__ == "__main__":
    print(f"Wrote {scrape_pages_view()}")
