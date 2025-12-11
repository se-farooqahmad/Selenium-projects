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
from scrapy.http import HtmlResponse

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

f = open("lowes_urls.txt", "r")
urls = [line.strip() for line in f.readlines()]
f.close()

with open("lowes_urls.txt", "a", encoding="utf-8") as file:
    for url in urls:
        driver.get(url)
        carousel_links = driver.find_elements(By.CSS_SELECTOR, 'a.carousel-container')
        hrefs = [link.get_attribute('href') for link in carousel_links]
        for href in hrefs:
            print(href)
            file.write(href + "\n")

