import time
import json
import pandas as pd
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class GoogleTrendsScraper:
    def __init__(self, headless=True):
        self.options = Options()
        if headless:
            self.options.add_argument('--headless')
        self.options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        self.options.add_argument('--no-sandbox')
        self.options.add_argument('--disable-dev-shm-usage')
        self.driver = None

    def init_driver(self):
        print("Initializing WebDriver...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=self.options)
        self.driver.set_page_load_timeout(30)
        return self.driver

    def handle_cookies(self):
        try:
            # Wait up to 5 seconds for a potential cookie dialog
            wait = WebDriverWait(self.driver, 5)
            # Common patterns for cookie buttons
            cookie_selectors = [
                "//button[contains(., 'Agree')]",
                "//button[contains(., 'Accept all')]",
                "//button[contains(., 'I agree')]"
            ]
            for selector in cookie_selectors:
                try:
                    button = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    button.click()
                    print("Cookies accepted.")
                    return
                except TimeoutException:
                    continue
        except Exception as e:
            print(f"Cookie handling skipped: {e}")

    def search_keyword(self, keyword, geo=''):
        url = f"https://trends.google.com/trends/explore?q={keyword}"
        if geo:
            url += f"&geo={geo}"

        print(f"Navigating to: {url}")
        self.driver.get(url)

        # Wait for the main chart to be visible as a proxy for page load
        try:
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "widget"))
            )
        except TimeoutException:
            print("Timed out waiting for trends widgets to load. Page might be blocked or empty.")

        self.handle_cookies()

        # Give it some time to fetch AJAX data
        time.sleep(5)

        # Scroll down to ensure all widgets are triggered
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)

    def get_intercepted_data(self):
        print("Extracting intercepted data...")
        results = {}
        for request in self.driver.requests:
            if request.response:
                body = request.response.body
                try:
                    decoded_body = body.decode('utf-8')
                    if decoded_body.startswith(")]}'"):
                        decoded_body = decoded_body[4:]

                    data = json.loads(decoded_body)

                    if 'multiline' in str(request.url):
                        results['interest_over_time'] = data
                    elif 'relatedqueries' in str(request.url):
                        results['related_queries'] = data
                    elif 'comparedgeo' in str(request.url):
                        results['interest_by_region'] = data
                except Exception:
                    continue
        return results

    def save_to_csv(self, results, keyword):
        # 1. Interest Over Time
        if 'interest_over_time' in results:
            try:
                timeline_data = results['interest_over_time']['default']['timelineData']
                df = pd.DataFrame(timeline_data)
                if not df.empty:
                    df['value'] = df['value'].apply(lambda x: x[0] if isinstance(x, list) else x)
                    filename = f"{keyword}_interest_over_time.csv"
                    df.to_csv(filename, index=False)
                    print(f"Saved interest over time to {filename}")
            except Exception as e:
                print(f"Error saving interest over time: {e}")

        # 2. Related Queries
        if 'related_queries' in results:
            try:
                # Top and Rising queries
                ranked_lists = results['related_queries']['default']['rankedList']
                for i, list_type in enumerate(['top', 'rising']):
                    queries = ranked_lists[i]['rankedKeyword']
                    df = pd.DataFrame(queries)
                    if not df.empty:
                        filename = f"{keyword}_related_queries_{list_type}.csv"
                        df.to_csv(filename, index=False)
                        print(f"Saved related queries ({list_type}) to {filename}")
            except Exception as e:
                print(f"Error saving related queries: {e}")

        # 3. Interest by Region
        if 'interest_by_region' in results:
            try:
                geo_data = results['interest_by_region']['default']['geoMapData']
                df = pd.DataFrame(geo_data)
                if not df.empty:
                    df['value'] = df['value'].apply(lambda x: x[0] if isinstance(x, list) else x)
                    filename = f"{keyword}_interest_by_region.csv"
                    df.to_csv(filename, index=False)
                    print(f"Saved interest by region to {filename}")
            except Exception as e:
                print(f"Error saving interest by region: {e}")

    def quit(self):
        if self.driver:
            self.driver.quit()
