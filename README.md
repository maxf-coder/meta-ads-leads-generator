# meta-ads

Scrape Meta ads with [Apify](https://apify.com/apify/facebook-ads-scraper), trim the
export and summarise it per advertiser page.

## Layout

```
.
├─ .env                  # local config (not committed)
├─ .env.example          # config template
├─ xlsx/                 # all data: raw_data.xlsx, clean_data.xlsx, pages.xlsx
└─ src/
   ├─ settings.py        # paths + Apify Actor input
   ├─ scraping.py        # raw_data.xlsx   (Apify -> xlsx)
   ├─ processing.py      # clean_data.xlsx (column trimming)
   ├─ dedup.py           # pages.xlsx      (one row per page)
   └─ main.py            # runs all three
```

## Setup

```bash
cp .env.example .env   # then fill in APIFY_TOKEN
uv sync
```

## Run

```bash
uv run python -m src.main              # scrape -> clean -> pages
uv run python -m src.main --skip-scrape  # reuse xlsx/raw_data.xlsx
```

Each step can also be run on its own, e.g.:

```bash
uv run python -m src.processing
uv run python -m src.dedup
```
