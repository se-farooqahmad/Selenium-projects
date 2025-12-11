import json
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from scrapy.http import HtmlResponse

# Function to create Chrome options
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

# Initialize WebDriver
options = create_options()
driver = webdriver.Chrome(options=options)

# Load URLs from file
with open("lowes_urls.txt", "r") as f:
    urls = [line.strip() for line in f.readlines()]

base_url = "https://www.lowes.com"
pd_urls = []

for url in urls:
    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))

        # Extract page source and create a Scrapy HtmlResponse object
        html_source = driver.page_source
        response = HtmlResponse(url=driver.current_url, body=html_source, encoding='utf-8')

        # Extract JSON data from script tag
        script_data = response.css('script:contains("__PRELOADED_STATE__")::text').get()
        if not script_data:
            print(f"Script data not found on page: {url}")
            continue

        script_match = re.search(r'({.*})', script_data)
        if not script_match:
            print(f"JSON data not found in script on page: {url}")
            continue

        json_data = json.loads(script_match.group(1))
        product_id = json_data['productId']
        variations_data = json_data['productDetails'][f'{product_id}']['product']['productVariantsV3']['variantUIData']

        # Extract and append full pdURLs
        for variation in variations_data:
            for value in variation.get("values", []):
                ids = value.get("ids", [])
                for item in ids:
                    pd_url = item.get("pdURL")
                    if pd_url:
                        full_url = base_url + pd_url
                        print(full_url)
                        pd_urls.append(full_url)

    except Exception as e:
        print(f"Error processing URL {url}: {e}")

# Close the WebDriver
driver.quit()

# Save new URLs to file
with open("lowes_urls.txt", "a", encoding="utf-8") as file:
    for url in pd_urls:
        file.write(url + "\n")
