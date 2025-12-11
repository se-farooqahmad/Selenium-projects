import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def create_options():
    options = Options()
    
    options.add_argument("--disable-blink-features")
    options.add_argument("--window-size=1920,1080")
    # options.add_argument("--headless=new")
    # options.add_argument("--disable-gpu")
    # options.add_argument("--incognito")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-blink-features=BlockCredentialedSubresources")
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

driver.get('https://www.dkhardware.com/screen-patio-storm-door-and-window-hardware-ZC49M0P1.html')
product_links_elements = driver.find_elements(By.CSS_SELECTOR,'.product-view a')
product_links = [element.get_attribute('href') for element in product_links_elements]
links = list(set(product_links))
for link in links:
    driver.get(link)
    brandname = driver.find_element(By.CSS_SELECTOR,'.brandname').text
    productname = driver.find_element(By.CSS_SELECTOR,'.productname').text
    try:
        button = WebDriverWait(driver, timeout=10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.variationtype-value:not(.pack)')))
        if button:
            variations = driver.find_elements(By.CSS_SELECTOR,'.variationtype-value:not(.pack)')
            for variation in variations:
                variation.click()
                brandname = driver.find_element(By.CSS_SELECTOR,'.brandname').text
                productname = driver.find_element(By.CSS_SELECTOR,'.productname').text
                print(f'{brandname} - {productname}')
    except Exception as e:
        print(f'{brandname} - {productname}')
        continue
