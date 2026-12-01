# meta-ads

Scrape Meta ads with [Apify](https://apify.com/apify/facebook-ads-scraper), trim the
export and summarise it per advertiser page.

## Layout

```
.
├─ .env                  # local config (not committed)
├─ .env.example          # config template
├─ data/                 # all data: raw_data.csv, clean_data.csv, pages.csv
└─ src/
   ├─ settings.py        # paths + Apify Actor input
   ├─ scraping.py        # raw_data.csv   (Apify -> data)
   ├─ processing.py      # clean_data.csv (column trimming)
   ├─ dedup.py           # pages.csv      (one row per page)
   ├─ select.py          # urls.txt + todo.csv (pages without a website)
   └─ main.py            # runs all of them
```

## Setup

```bash
cp .env.example .env   # then fill in APIFY_TOKEN
uv sync
```

## Run

```bash
uv run python -m src.main              # scrape -> clean -> pages -> shortlist
uv run python -m src.main --skip-scrape  # reuse data/raw_data.csv
```

Each step can also be run on its own, e.g.:

```bash
uv run python -m src.processing
uv run python -m src.dedup
```
