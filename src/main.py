"""Entry point for the meta ads pipeline: scrape -> clean -> pages -> shortlist -> details."""

import argparse

from src.dedup import deduplicate
from src.pages_view import scrape_pages_view
from src.processing import process
from src.results import build_results
from src.scraping import scrape
from src.select import select_pages


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scrape Meta ads with Apify and turn them into a page shortlist."
    )
    parser.add_argument("--skip-scrape", action="store_true", help="Reuse raw_data.csv instead of running the ads Actor.")
    parser.add_argument("--skip-pages", action="store_true", help="Skip the Facebook pages details run.")
    args = parser.parse_args()

    if args.skip_scrape:
        print("Skipping the Apify scrape, using the existing raw data.")
    else:
        print(f"Raw data written to {scrape()}")

    print(f"Cleaned data written to {process()}")
    print(f"Page summary written to {deduplicate()}")

    urls_file, todo_file = select_pages()
    print(f"Shortlist URLs written to {urls_file}")
    print(f"Shortlist written to {todo_file}")

    if args.skip_pages:
        print("Skipping the pages details run.")
    else:
        print(f"Pages view written to {scrape_pages_view()}")

    print(f"Results written to {build_results()}")


if __name__ == "__main__":
    main()
