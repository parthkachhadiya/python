import argparse
import sys
import os
from src.scraper import GoogleTrendsScraper

def main():
    parser = argparse.ArgumentParser(description='Google Trends Selenium Scraper')
    parser.add_argument('--keyword', type=str, required=True, help='Keyword to search for')
    parser.add_argument('--geo', type=str, default='', help='Geographic region (e.g., US, GB)')
    parser.add_argument('--visible', action='store_true', help='Run with a visible browser window (default is headless)')

    args = parser.parse_args()

    # Headless is True by default, unless --visible is specified
    scraper = GoogleTrendsScraper(headless=not args.visible)
    try:
        scraper.init_driver()
        scraper.search_keyword(args.keyword, geo=args.geo)
        results = scraper.get_intercepted_data()

        if results:
            print(f"Successfully collected data for {args.keyword}")
            scraper.save_to_csv(results, args.keyword)
        else:
            print("No data collected. It might be due to blocking (429) or the keyword having no data.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        scraper.quit()

if __name__ == "__main__":
    main()
