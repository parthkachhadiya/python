# Google Trends Location Utility

This utility allows you to fetch Google Trends data for different keywords across various locations using the `pytrends` library.

## Features

- **Fetch Interest by Region**: Get global interest comparison for keywords across all countries.
- **Fetch Interest Over Time for Specific Locations**: Get detailed historical data for specific countries or regions.
- **Proxy Support**: Load proxies from `proxies.csv` to avoid rate limiting.
- **Retry Mechanism**: Automatically retries with a different proxy if a request fails (e.g., due to a 429 error).
- **Automatic CSV Export**: Saves results directly to CSV files for easy analysis.

## Requirements

- Python 3.7+
- `pytrends`
- `pandas`

## Installation

```bash
pip install pytrends pandas
```

## Proxies Configuration

Create a `proxies.csv` file in the root directory (or where you run the script). Add one proxy per line in the following format:
- `http://host:port`
- `http://user:pass@host:port`

Example `proxies.csv`:
```
http://10.10.1.10:8000
http://user:pass@10.10.1.11:8000
```

## Usage

You can use the functions in `google_trends_locations.py` or run the script directly.

### Running the script directly

Modify the `if __name__ == "__main__":` block at the bottom of `google_trends_locations.py` to set your desired keywords and locations, then run:

```bash
python google_trends_locations.py
```

### Using as a module

```python
from google_trends_locations import fetch_trends_by_location, fetch_trends_for_specific_locations

# 1. Compare interest across different countries
fetch_trends_by_location(["Python", "AI"])

# 2. Get detailed trends for specific locations
locations = ["US", "GB", "IN"]
fetch_trends_for_specific_locations(["Python", "AI"], locations)
```

## Output

The script creates an `output/` directory containing:
- `interest_by_region.csv`: Global comparison.
- `trends_{GEO_CODE}.csv`: Historical data for each specified location.

## Geo Codes

Common ISO 3166-1 alpha-2 country codes:
- `US`: United States
- `GB`: United Kingdom
- `IN`: India
- `DE`: Germany
- `CA`: Canada

You can also specify sub-regions like `US-CA` (California) or `GB-ENG` (England).
