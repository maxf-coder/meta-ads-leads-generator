"""Aggregate cleaned ads into one row per advertiser page."""

from itertools import chain
from pathlib import Path

import pandas as pd

from src import settings


def _unique(values) -> str:
    return " | ".join(sorted({str(value) for value in values if pd.notna(value)}))


def deduplicate() -> Path:
    """Write ``settings.PAGES_FILE`` from the cleaned data and return its path."""
    df = pd.read_csv(
        settings.CLEAN_DATA_FILE,
        dtype={"pageId": str, "adArchiveId": str},
        encoding=settings.CSV_ENCODING,
    )

    link_cols = [
        column for column in df.columns
        if column in {"snapshot/linkUrl", "snapshot/caption"}
        or "cards/" in column
        or "extraLinks" in column
    ]
    df["all_links"] = df[link_cols].apply(
        lambda row: [str(value) for value in row if pd.notna(value)], axis=1
    )

    out = df.groupby("pageId").agg(
        pageName=("pageName", "first"),
        pageUrl=("snapshot/pageProfileUri", "first"),
        category=("snapshot/pageCategories/0", "first"),
        likes=("snapshot/pageLikeCount", "first"),
        first_ad_start=("startDate", "min"),
        ads_count=("adArchiveId", "count"),
        ctas=("snapshot/ctaType", lambda s: ", ".join(sorted(set(s.dropna())))),
        all_links=("all_links", lambda s: _unique(chain.from_iterable(s))),
    ).reset_index()

    out["first_ad_start"] = pd.to_datetime(out["first_ad_start"], unit="s")

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(settings.PAGES_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.PAGES_FILE


if __name__ == "__main__":
    print(f"Wrote {deduplicate()}")
