"""Shared Apify plumbing: run an Actor and return its dataset as a flat DataFrame."""

from typing import Any

import pandas as pd
from apify_client import ApifyClient

from src import settings


def flatten(obj: Any, parent: str = "") -> dict[str, Any]:
    """Flatten nested dicts and lists into slash-separated column names.

    ``{"a": {"b": 1}, "c": [{"d": 2}]}`` becomes ``{"a/b": 1, "c/0/d": 2}``.
    Empty containers and ``None`` values are dropped.
    """
    flat: dict[str, Any] = {}
    if isinstance(obj, dict):
        for key, value in obj.items():
            flat.update(flatten(value, f"{parent}/{key}" if parent else str(key)))
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            flat.update(flatten(value, f"{parent}/{index}"))
    elif obj is not None:
        flat[parent] = obj
    return flat


def run_actor(
    actor_id: str,
    run_input: dict,
    token: str | None = None,
    token_name: str = "APIFY_TOKEN",
) -> pd.DataFrame:
    """Run an Apify Actor to completion and return its dataset as a flat DataFrame."""
    token = token or settings.APIFY_TOKEN
    if not token:
        raise RuntimeError(f"{token_name} is not set. Add your Apify API token to .env first.")

    client = ApifyClient(token)
    run = client.actor(actor_id).call(run_input=run_input)

    if run is None:
        raise RuntimeError("Apify did not return a run object.")
    if run.status != "SUCCEEDED":
        detail = f" ({run.status_message})" if run.status_message else ""
        raise RuntimeError(f"Apify run {run.id} finished with status {run.status!r}{detail}.")

    items = client.dataset(run.default_dataset_id).iterate_items()
    df = pd.DataFrame([flatten(item) for item in items])
    if df.empty:
        raise RuntimeError(f"Apify run {run.id} returned no items.")
    return df
