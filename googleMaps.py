import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time


def create_options():
    options = Options()
    
    # options.add_argument("--disable-blink-features")
    options.add_argument("--window-size=1920,1080")
    # options.add_argument("--headless=new")
    # options.add_argument("--disable-gpu")
    # options.add_argument("--incognito")
    # options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    # options.add_argument("--disable-blink-features=AutomationControlled")
    # options.add_argument("--disable-blink-features=BlockCredentialedSubresources")
    # options.add_argument("--disable-popup-blocking")
    # options.add_argument("--disable-notifications")
    # options.add_experimental_option("excludeSwitches", ["enable-automation"])
    # options.add_experimental_option("useAutomationExtension", False)
    
    # preferences = {
    #     "profile.default_content_settings.images": 2,
    #     "profile.managed_default_content_settings.images": 2,
    # }

    # options.add_experimental_option("prefs", preferences)

    return options

options = create_options()

driver = webdriver.Chrome(options=options)

driver.get('https://www.google.com/maps/@31.5434822,74.2766182,15z?entry=ttu')

keywords = ['Restaurants,Chicago', 'Clothing, Lahore']

search_area = driver.find_element(By.ID, 'searchboxinput')
search_area.click()
for keyword in keywords:
    search_area.send_keys(keyword)
    search_area.send_keys(Keys.ENTER)
    time.sleep(5)
    driver.find_element(By.CSS_SELECTOR,'.L1xEbb h1').click()
    # Scroll to the bottom of the page
    # SCROLL_PAUSE_TIME = 2

    # while True:
    #     # Scroll down to bottom
    #     driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    #     # Wait to load page
    #     time.sleep(SCROLL_PAUSE_TIME)
    #     new_height = driver.execute_script("return document.body.scrollHeight")
    #     try:
    #         find = driver.find_element(By.CSS_SELECTOR,'span[class*="HlvSq"]')
    #         if find:
    #             break
    #     except:
    #         last_height = new_height
    #     finally:
    #         driver.back()
    #         driver.back()
    #         search_area.clear()
    # iframe = driver.find_element(By.CSS_SELECTOR, "span[class*='HlvSq']")
    # ActionChains(driver)\
    #     .scroll_to_element(iframe)\
    #     .perform()

    # assert _in_viewport(driver, iframe)
    prev_height = -1
    max_scrolls = 100
    scroll_count = 0

    while scroll_count < max_scrolls:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)  # give some time for new results to load
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == prev_height:
            break
        prev_height = new_height
        scroll_count += 1
    driver.back()
    search_area.clear()
