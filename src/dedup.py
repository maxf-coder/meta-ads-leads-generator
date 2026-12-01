"""Aggregate cleaned ads into one row per advertiser page."""

from pathlib import Path

import pandas as pd

from src import settings


def _link_columns(df: pd.DataFrame) -> list[str]:
    fixed = [column for column in ("snapshot/linkUrl", "snapshot/caption") if column in df.columns]
    creative = [column for column in df.columns if "cards/" in column or "extraLinks" in column]
    return fixed + creative


def deduplicate() -> Path:
    """Write ``settings.PAGES_FILE`` from the cleaned data and return its path."""
    df = pd.read_csv(
        settings.CLEAN_DATA_FILE,
        dtype={"pageId": str, "adArchiveId": str},
        encoding=settings.CSV_ENCODING,
    )

    link_cols = _link_columns(df)
    df["all_links"] = df[link_cols].apply(
        lambda row: " | ".join(sorted({str(value) for value in row if pd.notna(value)})),
        axis=1,
    )

    out = df.groupby("pageId").agg(
        pageName=("pageName", "first"),
        pageUrl=("snapshot/pageProfileUri", "first"),
        category=("snapshot/pageCategories/0", "first"),
        likes=("snapshot/pageLikeCount", "first"),
        first_ad_start=("startDate", "min"),
        ads_count=("adArchiveId", "count"),
        ctas=("snapshot/ctaType", lambda s: ", ".join(sorted(set(s.dropna())))),
        all_links=(
            "all_links",
            lambda s: " | ".join(sorted({link for value in s for link in value.split(" | ") if link})),
        ),
    ).reset_index()

    out["first_ad_start"] = pd.to_datetime(out["first_ad_start"], unit="s")

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(settings.PAGES_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.PAGES_FILE


if __name__ == "__main__":
    print(f"Wrote {deduplicate()}")
