# Google Trends Selenium Scraper

A robust Google Trends scraper using Selenium and Selenium-wire to intercept AJAX responses and extract high-quality data.

## Features

- **Interest Over Time**: Extracts historical trend data.
- **Related Queries**: Captures related search terms (Top and Rising).
- **Interest by Region**: Gets geographic distribution of interest.
- **Headless Mode**: Supports running without a GUI (perfect for servers).
- **Cookie Handling**: Automatically handles Google's cookie consent dialogs using smart waiting.

## Installation

1. Ensure you have Python 3.8+ installed.
2. Install Google Chrome.
3. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the scraper using the `main.py` entry point:

```bash
python main.py --keyword "Python" --geo "US"
```

### Arguments

- `--keyword`: (Required) The search term you want to scrape.
- `--geo`: (Optional) Two-letter country code (e.g., US, GB, IN). Defaults to worldwide.
- `--visible`: (Optional) Add this flag to run in a visible browser window (defaults to headless).

## Project Structure

- `main.py`: CLI entry point.
- `src/scraper.py`: Core logic for Selenium initialization and data extraction.
- `requirements.txt`: Python dependencies.
- `README.md`: Project documentation.

## Troubleshooting

If you encounter "Error 429 (Too Many Requests)", Google has temporarily rate-limited your IP address. This is common when scraping from cloud infrastructure. Try using a proxy or waiting before running again.

## License

MIT
