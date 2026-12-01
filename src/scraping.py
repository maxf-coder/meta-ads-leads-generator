"""Fetch Meta ads from Apify and store them as data/raw_data.csv."""

from pathlib import Path

from src import settings
from src.apify_runner import run_actor


def scrape() -> Path:
    """Run the ads Actor and write its dataset to ``settings.RAW_DATA_FILE``."""
    if settings.ADS_INPUT["onlyTotal"]:
        raise RuntimeError(
            "APIFY_ONLY_TOTAL is enabled, but the pipeline needs individual ads. "
            "Set APIFY_ONLY_TOTAL=false."
        )

    df = run_actor(settings.APIFY_ACTOR_ID, settings.build_run_input(), settings.APIFY_TOKEN)

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.RAW_DATA_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.RAW_DATA_FILE


if __name__ == "__main__":
    print(f"Wrote {scrape()}")
