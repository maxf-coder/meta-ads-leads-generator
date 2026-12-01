"""Shortlist pages that do not have a website of their own."""

from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

from src import settings

# Domains that do not count as the page's own website.
SOCIAL_DOMAINS = (
    "facebook.com", "instagram.com", "wa.me", "m.me", "wolt.com",
    "glovoapp.com", "booking.com", "google.com", "fbgeo",
)


def _host(link: str) -> str:
    """Return the bare hostname of a link, or "" for non-web links."""
    link = link.strip().lower()
    if not link:
        return ""

    if "://" in link:
        parts = urlsplit(link)
        if parts.scheme not in ("http", "https"):
            return ""
        host = parts.hostname or ""
    elif link.startswith(("mailto:", "tel:", "sms:")):
        return ""
    else:
        host = link.split("/", 1)[0]

    host = host.split("@")[-1].split(":")[0].rstrip(".")
    return host[4:] if host.startswith("www.") else host


def has_site(all_links) -> bool:
    """True when at least one link points to a domain outside SOCIAL_DOMAINS."""
    raw = "" if pd.isna(all_links) else str(all_links)
    hosts = (_host(link) for link in raw.split("|"))
    return any(
        host and not any(host == domain or host.endswith("." + domain) for domain in SOCIAL_DOMAINS)
        for host in hosts
    )


def select_pages() -> tuple[Path, Path]:
    """Write the shortlist to ``settings.URLS_FILE`` and ``settings.TODO_FILE``."""
    pages = pd.read_csv(
        settings.PAGES_FILE,
        dtype={"pageId": str},
        encoding=settings.CSV_ENCODING,
    )

    pages["has_site_link"] = pages["all_links"].apply(has_site)
    pages["likes"] = pd.to_numeric(pages["likes"], errors="coerce")

    todo = pages[(~pages["has_site_link"]) & (pages["likes"] < settings.LIKES_THRESHOLD)]

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    todo["pageUrl"].to_csv(settings.URLS_FILE, index=False, header=False)
    todo.to_csv(settings.TODO_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.URLS_FILE, settings.TODO_FILE


if __name__ == "__main__":
    urls_file, todo_file = select_pages()
    print(f"Wrote {urls_file}")
    print(f"Wrote {todo_file}")
