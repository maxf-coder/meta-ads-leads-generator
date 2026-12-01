"""Turn the pages Actor output into one row per shortlisted page: data/results.csv."""

from pathlib import Path

import pandas as pd

from src import settings

COLUMNS = [
    "url",
    "error",
    "pageId",
    "title",
    "facebookUrl",
    "category",
    "address",
    "website",
    "phone",
    "email",
    "whatsapp_number",
    "wa_number",
    "instagram/0/url",
    "followers",
    "ratingOverall",
    "ratingCount",
    "ad_status",
    "creation_date",
]

INTEGER_COLUMNS = {"followers", "ratingOverall", "ratingCount"}


def _norm(link: str) -> str:
    """Normalise a page URL so shortlist and Actor URLs compare equal."""
    link = str(link).strip().lower()
    for prefix in ("https://www.", "http://www.", "https://", "http://"):
        if link.startswith(prefix):
            link = link[len(prefix) :]
            break
    return link.rstrip("/")


def _read(path: Path, step: str) -> pd.DataFrame:
    if not path.exists():
        raise RuntimeError(f"{path} not found. Run the {step} step first.")
    return pd.read_csv(
        path, dtype=str, encoding=settings.CSV_ENCODING, keep_default_na=False
    )


def _int(value: str) -> int | str:
    try:
        return int(float(value))
    except ValueError:
        return value


def _index(pages: pd.DataFrame) -> dict[str, pd.Series]:
    """Map every URL the Actor returned (input URL or page URL) to its row."""
    by_link: dict[str, pd.Series] = {}
    for _, row in pages.iterrows():
        for column in ("url", "facebookUrl"):
            key = _norm(row.get(column, ""))
            if key:
                by_link.setdefault(key, row)
    return by_link


def build_results() -> Path:
    """Write ``settings.RESULTS_FILE`` and return its path."""
    pages = _read(settings.PAGES_VIEW_FILE, "pages")
    todo = _read(settings.TODO_FILE, "select")
    by_link = _index(pages)

    records = []
    for input_url in todo["pageUrl"]:
        match = by_link.get(_norm(input_url))
        record = {
            column: "" if match is None else str(match.get(column, "")).strip()
            for column in COLUMNS
        }
        record["url"] = input_url.strip()
        if match is None:
            record["error"] = "no_data"
        for column in INTEGER_COLUMNS:
            record[column] = _int(record[column])
        records.append(record)

    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records, columns=COLUMNS).to_csv(
        settings.RESULTS_FILE, index=False, encoding=settings.CSV_ENCODING
    )
    return settings.RESULTS_FILE


if __name__ == "__main__":
    print(f"Wrote {build_results()}")
