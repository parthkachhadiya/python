from pytrends.request import TrendReq
import pandas as pd
import time
import os
import csv
import random

def load_proxies(file_path='proxies.csv'):
    """Loads proxies from a CSV file. Assumes one proxy per line."""
    proxies = []
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                for row in reader:
                    if row and row[0].strip() and not row[0].startswith('#'):
                        proxies.append(row[0].strip())
        except Exception as e:
            print(f"Error reading proxies.csv: {e}")
    return proxies

def get_pytrends(proxies=None):
    """Initializes TrendReq with a random proxy if available."""
    if proxies:
        proxy = random.choice(proxies)
        print(f"Using proxy: {proxy}")
        return TrendReq(hl='en-US', tz=360, proxies=[proxy], timeout=(10, 25))
    return TrendReq(hl='en-US', tz=360)

def execute_with_retry(func, proxies, *args, **kwargs):
    """Executes a function with retries and proxy switching."""
    max_retries = 3 if proxies else 1

    for attempt in range(max_retries):
        try:
            pytrends = get_pytrends(proxies)
            return func(pytrends, *args, **kwargs)
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                wait_time = random.uniform(2, 5)
                print(f"Retrying in {wait_time:.2f} seconds...")
                time.sleep(wait_time)
            else:
                print("Max retries reached.")
                raise e

def _fetch_interest_by_region(pytrends, keywords, timeframe):
    pytrends.build_payload(keywords, timeframe=timeframe)
    return pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=True, inc_geo_code=True)

def fetch_trends_by_location(keywords, timeframe='today 5-y', output_dir='output', proxies=None):
    """
    Fetches Google Trends data showing interest by region/country for a list of keywords.
    """
    print(f"Fetching interest by region for keywords: {keywords}")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    try:
        region_df = execute_with_retry(_fetch_interest_by_region, proxies, keywords, timeframe)

        if region_df is not None:
            output_file = os.path.join(output_dir, 'interest_by_region.csv')
            region_df.to_csv(output_file)
            print(f"Successfully saved interest by region to {output_file}")
            return region_df
    except Exception as e:
        print(f"Failed to fetch interest by region after retries: {e}")
        return None

def _fetch_interest_over_time(pytrends, keywords, timeframe, geo):
    pytrends.build_payload(keywords, timeframe=timeframe, geo=geo)
    return pytrends.interest_over_time()

def fetch_trends_for_specific_locations(keywords, locations, timeframe='today 12-m', output_dir='output', proxies=None):
    """
    Fetches Google Trends interest over time for a list of keywords in specific locations.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for loc in locations:
        print(f"Fetching interest over time for location: {loc}")
        try:
            df = execute_with_retry(_fetch_interest_over_time, proxies, keywords, timeframe, loc)

            if df is not None and not df.empty:
                if 'isPartial' in df.columns:
                    df = df.drop(columns=['isPartial'])

                output_file = os.path.join(output_dir, f'trends_{loc}.csv')
                df.to_csv(output_file)
                print(f"Successfully saved trends for {loc} to {output_file}")
            else:
                print(f"No data found for location: {loc}")

            time.sleep(random.uniform(1, 3))
        except Exception as e:
            print(f"Error fetching data for {loc} after retries: {e}")

if __name__ == "__main__":
    search_keywords = ["Python", "Data Science"]
    target_locations = ["US", "GB", "IN", "DE", "CA"]

    # Load proxies once
    all_proxies = load_proxies()

    # 1. Fetch global comparison by country
    fetch_trends_by_location(search_keywords, proxies=all_proxies)

    # 2. Fetch detailed interest over time for specific locations
    fetch_trends_for_specific_locations(search_keywords, target_locations, proxies=all_proxies)
