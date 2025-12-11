import json
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from scrapy.http import HtmlResponse
import csv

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

options = create_options()
driver = webdriver.Chrome(options=options)

# driver = webdriver.Chrome()

def scroll(driver, scroll_pause_time=3, scroll_increment=1400):
    last_height = driver.execute_script("return document.body.scrollHeight")  # Get initial scroll height

    while True:
        # Scroll down by the increment
        driver.execute_script(f"window.scrollBy(0, {scroll_increment});")
        
        # Wait for the content to load
        time.sleep(scroll_pause_time)
        
        # Calculate new scroll height after scrolling
        new_height = driver.execute_script("return document.body.scrollHeight")
        
        # Break if no new content is loaded (reached the bottom)
        if new_height == last_height:
            break
        last_height = new_height
product_urls = []
# Open the file in append mode to store URLs
with open("cabinet_urls.txt", "a", encoding="utf-8") as file:
        f = open("cabinet_links.txt", "r")
        urls = [line.strip() for line in f.readlines()]
        f.close()
        # Generate Scrapy requests for each URL
        for url in urls:
            driver.get(url)

            previous_page_url = None  # Track the URL of the previous page to detect when we're stuck

            while True:
                # Scroll through the current page to load all products
                scroll(driver)
                time.sleep(1)
                scroll(driver)
                time.sleep(1)
                scroll(driver)
                time.sleep(1)
                scroll(driver)        

                # Collect product links from the current page
                products = driver.find_elements(By.CSS_SELECTOR, '[aria-label="Link"]')
                for product in products:
                    url = product.get_attribute("href")
                    if url and url not in product_urls:
                        product_urls.append(url)

                        # Write the URL to the file
                        file.write(url + "\n")

                        # Print the URL to the console
                        print(url)
                        print(f"Collected {len(product_urls)} URLs")

                # Check for and navigate to the next page
                try:
                    next_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, '[aria-label="Skip to Next Page"]'))
                    )

                    # Detect if we're stuck on the last page
                    current_page_url = driver.current_url
                    if current_page_url == previous_page_url:
                        print("Reached the last page. Exiting.")
                        break

                    previous_page_url = current_page_url  # Update the tracker

                    # Click the next button to proceed
                    ActionChains(driver).move_to_element(next_button).click(next_button).perform()
                    time.sleep(2)
                except Exception:
                    print("No more pages or pagination failed.")
                    break

# Print the collected product URLs
print(f"Collected {len(product_urls)} product URLs:")