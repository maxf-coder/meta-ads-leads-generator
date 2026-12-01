# meta-ads

Scrape Meta ads with [Apify](https://apify.com/apify/facebook-ads-scraper), trim the
export and summarise it per advertiser page.

## Layout

```
.
├─ .env                  # local config (not committed)
├─ .env.example          # config template
├─ data/                 # all data: raw_data.csv, clean_data.csv, pages.csv, todo.csv, urls.txt, pages_view.csv
└─ src/
   ├─ settings.py        # paths + Apify Actor input
   ├─ apify_runner.py    # run an Apify Actor -> flat DataFrame
   ├─ scraping.py        # raw_data.csv   (Apify -> data)
   ├─ processing.py      # clean_data.csv (column trimming)
   ├─ dedup.py           # pages.csv      (one row per page)
   ├─ select.py          # urls.txt + todo.csv (pages without a website)
   ├─ pages_view.py      # pages_view.csv (details of the shortlisted pages)
   ├─ results.py         # results.csv    (trimmed one-row-per-page view)
   └─ main.py            # runs all of them
```

## Setup

```bash
cp .env.example .env   # then fill in APIFY_TOKEN
uv sync
```

`APIFY_TOKEN` pays for the ads Actor, `APIFY_PAGES_TOKEN` for the pages Actor. Leave
`APIFY_PAGES_TOKEN` empty to use the same token for both.

## Run

```bash
uv run python -m src.main                          # ads + pages (two Apify runs)
uv run python -m src.main --skip-scrape            # reuse data/raw_data.csv, run pages
uv run python -m src.main --skip-scrape --skip-pages  # fully offline
```

Each step can also be run on its own, e.g.:

```bash
uv run python -m src.processing
uv run python -m src.dedup
uv run python -m src.select
uv run python -m src.pages_view
uv run python -m src.results
```
