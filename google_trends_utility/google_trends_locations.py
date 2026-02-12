from pytrends.request import TrendReq
import pandas as pd
import time
import os

def fetch_trends_by_location(keywords, timeframe='today 5-y', output_dir='output'):
    """
    Fetches Google Trends data showing interest by region/country for a list of keywords.
    """
    print(f"Initializing Google Trends request for keywords: {keywords}")
    pytrends = TrendReq(hl='en-US', tz=360)

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Build payload
    pytrends.build_payload(keywords, timeframe=timeframe)

    # Get Interest by Region
    print("Fetching interest by region...")
    try:
        region_df = pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=True, inc_geo_code=True)

        output_file = os.path.join(output_dir, 'interest_by_region.csv')
        region_df.to_csv(output_file)
        print(f"Successfully saved interest by region to {output_file}")
        return region_df
    except Exception as e:
        print(f"Error fetching interest by region: {e}")
        return None

def fetch_trends_for_specific_locations(keywords, locations, timeframe='today 12-m', output_dir='output'):
    """
    Fetches Google Trends interest over time for a list of keywords in specific locations.
    """
    pytrends = TrendReq(hl='en-US', tz=360)

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for loc in locations:
        print(f"Fetching interest over time for location: {loc}")
        try:
            pytrends.build_payload(keywords, timeframe=timeframe, geo=loc)
            df = pytrends.interest_over_time()

            if not df.empty:
                # Remove 'isPartial' column if it exists
                if 'isPartial' in df.columns:
                    df = df.drop(columns=['isPartial'])

                output_file = os.path.join(output_dir, f'trends_{loc}.csv')
                df.to_csv(output_file)
                print(f"Successfully saved trends for {loc} to {output_file}")
            else:
                print(f"No data found for location: {loc}")

            # Sleep to avoid hitting rate limits
            time.sleep(2)
        except Exception as e:
            print(f"Error fetching data for {loc}: {e}")

if __name__ == "__main__":
    # Example usage
    search_keywords = ["Python", "Data Science"]
    target_locations = ["US", "GB", "IN", "DE", "CA"]

    # 1. Fetch global comparison by country
    fetch_trends_by_location(search_keywords)

    # 2. Fetch detailed interest over time for specific locations
    fetch_trends_for_specific_locations(search_keywords, target_locations)
