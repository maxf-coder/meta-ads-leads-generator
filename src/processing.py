"""Trim the raw Apify export down to the columns the analysis needs."""

from pathlib import Path

import pandas as pd

from src import settings


def _keep_columns() -> list[str]:
    return [
        "pageId", "pageName", "snapshot/pageProfileUri",
        "snapshot/pageCategories/0", "snapshot/pageCategories/1", "snapshot/pageCategories/2",
        "snapshot/pageLikeCount", "startDate", "isActive",
        "snapshot/linkUrl", "snapshot/caption",
        *[f"snapshot/cards/{i}/linkUrl" for i in range(settings.CARDS_COUNT)],
        *[f"snapshot/extraLinks/{i}" for i in range(settings.EXTRA_LINKS_COUNT)],
        "snapshot/ctaType", "snapshot/body/text", "snapshot/title", "adArchiveId",
    ]


def process() -> Path:
    """Write ``settings.CLEAN_DATA_FILE`` from the raw export and return its path."""
    df = pd.read_csv(
        settings.RAW_DATA_FILE,
        dtype={"pageId": str, "adArchiveId": str},
        encoding=settings.CSV_ENCODING,
        low_memory=False,
    )

    wanted = _keep_columns()
    missing = [column for column in wanted if column not in df.columns]
    if missing:
        print(f"Skipping {len(missing)} column(s) missing from raw data: {', '.join(missing)}")

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df[[column for column in wanted if column in df.columns]].to_csv(
        settings.CLEAN_DATA_FILE, index=False, encoding=settings.CSV_ENCODING
    )
    return settings.CLEAN_DATA_FILE


if __name__ == "__main__":
    print(f"Wrote {process()}")
