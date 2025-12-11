import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from scrapy.http import HtmlResponse
import time

# Function to create browser options
def create_options():
    options = Options()
    options.add_argument("--disable-blink-features")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    preferences = {
        "profile.default_content_settings.images": 2,
        "profile.managed_default_content_settings.images": 2,
    }
    options.add_experimental_option("prefs", preferences)
    return options

# Initialize the WebDriver
options = create_options()
driver = webdriver.Chrome(options=options)

# Base URL
base_url = "https://www.lowes.com"

# Read URLs from file
with open("lowes_urls.txt", "r") as f:
    urls = [line.strip() for line in f.readlines()]

# List to store full URLs
pd_urls = []

# Process each URL
for url in urls:
    driver.get(url)
    time.sleep(1)  # Allow page to load
    html_source = driver.page_source
    response = HtmlResponse(url=driver.current_url, body=html_source, encoding='utf-8')

    # Extract script containing JSON data
    script_data = response.css('script:contains("__PRELOADED_STATE__")::text').get()

    # Extract JSON from the script
    script_match = re.search(r'({.*})', script_data)

    json_data = json.loads(script_match.group(1))
    product_id = json_data.get('productId')

    # Navigate to product variants
    product_details = json_data.get('productDetails', {})
    product_data = product_details.get(f'{product_id}', {}).get('product', {})
    variants_data = product_data.get('productVariantsV3', {}).get('variantUIData', [])

    # Extract and append full pdURLs
    for variation in variants_data:
        for value in variation.get("values", []):
            ids = value.get("ids", [])
            for item in ids:
                pd_url = item.get("pdURL")
                if pd_url:
                    full_url = base_url + pd_url
                    print(full_url)
                    pd_urls.append(full_url)

# Close the WebDriver
driver.quit()


with open("lowes_urls.txt", "a", encoding="utf-8") as file:
    for url in pd_urls:
        file.write(url + "\n")
