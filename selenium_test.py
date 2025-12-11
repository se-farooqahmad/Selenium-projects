import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

# from selenium.webdriver import WebElement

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
    
    # preferences = {
    #     "profile.default_content_settings.images": 2,
    #     "profile.managed_default_content_settings.images": 2,
    # }

    # options.add_experimental_option("prefs", preferences)

    return options

options = create_options()
# driver = webdriver.Chrome(options=options)
# driver = webdriver.Chrome()
driver = webdriver.Chrome(options=options)
driver.get('https://www.mazeliving.co.uk/feeds/sitemap-products-1.xml')
urls_elements = driver.find_elements(By.XPATH, '//*[@class="pretty-print"]//*[contains(text(), "https://")]')
urls = [element.text for element in urls_elements]

for url in urls:
    driver.get(url)
    try:
        raw_data = driver.find_element(By.XPATH, '//script[@type="application/ld+json" and contains(text(), "Product")]')
        data = json.loads(raw_data.get_attribute("innerText"))
        print(data['name'])
    except Exception:
        time.sleep(5)
        breakpoint()
        # WebDriverWait(driver, timeout=10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[type="checkbox"]'))).click()
        WebDriverWait(driver, 20).until(EC.frame_to_be_available_and_switch_to_it((By.CSS_SELECTOR,"iframe[title='Widget containing a Cloudflare security challenge']")))
        WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "label.ctp-checkbox-label"))).click()
        # raw_data = WebDriverWait(driver, timeout=10).until(EC.element_to_be_clickable(By.XPATH, '//script[@type="application/ld+json" and contains(text(), "Product")]'))
        # data = json.loads(raw_data.get_attribute("innerText"))
        # print(data['name'])
    finally:
        time.sleep(5)
    
