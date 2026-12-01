"""Fetch Meta ads from Apify and store them as data/raw_data.csv."""

from pathlib import Path
from typing import Any, Iterable

import pandas as pd
from apify_client import ApifyClient

from src import settings


def _flatten(obj: Any, parent: str = "") -> dict[str, Any]:
    """Flatten nested dicts and lists into slash-separated column names.

    ``{"a": {"b": 1}, "c": [{"d": 2}]}`` becomes
    ``{"a/b": 1, "c/0/d": 2}``. Empty containers and ``None`` values are dropped.
    """
    flat: dict[str, Any] = {}
    if isinstance(obj, dict):
        for key, value in obj.items():
            flat.update(_flatten(value, f"{parent}/{key}" if parent else str(key)))
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            flat.update(_flatten(value, f"{parent}/{index}"))
    elif obj is not None:
        flat[parent] = obj
    return flat


def _items_to_frame(items: Iterable[dict]) -> pd.DataFrame:
    return pd.DataFrame([_flatten(item) for item in items])


def scrape() -> Path:
    """Run the Apify Actor and write its dataset to ``settings.RAW_DATA_FILE``."""
    if not settings.APIFY_TOKEN:
        raise RuntimeError(
            "APIFY_TOKEN is not set. Add your Apify API token to .env first."
        )
    if settings.ONLY_TOTAL:
        raise RuntimeError(
            "APIFY_ONLY_TOTAL is enabled, but the pipeline needs individual ads. "
            "Set APIFY_ONLY_TOTAL=false."
        )

    run_input = settings.build_run_input()

    client = ApifyClient(settings.APIFY_TOKEN)
    run = client.actor(settings.APIFY_ACTOR_ID).call(run_input=run_input)

    if run is None:
        raise RuntimeError("Apify did not return a run object.")
    if run.status != "SUCCEEDED":
        detail = f" ({run.status_message})" if run.status_message else ""
        raise RuntimeError(f"Apify run {run.id} finished with status {run.status!r}{detail}.")

    df = _items_to_frame(client.dataset(run.default_dataset_id).iterate_items())
    if df.empty:
        raise RuntimeError(f"Apify run {run.id} returned no items.")

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.RAW_DATA_FILE, index=False, encoding=settings.CSV_ENCODING)
    return settings.RAW_DATA_FILE


if __name__ == "__main__":
    print(f"Wrote {scrape()}")
