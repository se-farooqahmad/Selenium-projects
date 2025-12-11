import time
import csv
import os
import json

from scrapy.http import HtmlResponse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import pyautogui
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service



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
    options.add_extension('coupert.crx')
    preferences = {
        # "profile.default_content_settings.images": 2,
        # "profile.managed_default_content_settings.images": 2,
    }

    options.add_experimental_option("prefs", preferences)

    return options


f = open("products.txt", "r")
products = [line.strip() for line in f.readlines()]
f.close()

f = open("login.txt", "r")
lines = f.readlines()
email = lines[0].strip()
password = lines[1].strip()
f.close()
options = create_options()

driver = webdriver.Chrome(options=options)


def sign_in_to_coupert():
    try:
        driver.switch_to.window(driver.window_handles[-1]) 
        
        email_field = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//input[@type="email"]'))
        )
        email_field.send_keys(email)  
        
        password_field = driver.find_element(By.XPATH, '//input[@type="password"]')
        password_field.send_keys(password)  
        
        login_button = driver.find_element(By.XPATH, '//button[contains(text(),"Sign In")]')
        login_button.click()
        
        time.sleep(2)

    except Exception as e:
        print(f"An error occurred while signing in: {e}")

driver.get(f'https://www.amazon.com/dp/{products[0]}/')
original_tab = driver.current_window_handle

window_handles = driver.window_handles

for handle in window_handles:
    if handle != original_tab:
        driver.switch_to.window(handle)
        break

driver.close()

driver.switch_to.window(original_tab)
# sign_in_to_coupert()
csv_file_path = 'coupert_products.csv'


file_exists = os.path.isfile(csv_file_path)

with open(csv_file_path, mode='a', newline='', encoding='utf-8') as file:
    fieldnames = ['ASIN', 'Seller', 'Price']
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    if not file_exists:
        writer.writeheader()
for product in products:

    driver.get(f'https://www.amazon.com/dp/{product}/')
    
    # time.sleep(15)
    try:
        WebDriverWait(driver, 120).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#apex_desktop + div[style*='!important']")))
        box = driver.find_element(By.CSS_SELECTOR, "#apex_desktop + div[style*='!important']") 
        actions = ActionChains(driver)
        actions.move_to_element_with_offset(box, -50, 0).click().perform()
        time.sleep(2)
        driver.switch_to.window(driver.window_handles[-1])
        scrapy_response = HtmlResponse(url=driver.current_url, body=driver.page_source, encoding='utf-8') 
        script_tag = scrapy_response.css('#__NEXT_DATA__::text').get()
        data = json.loads(script_tag)['props']['pageProps']['responseData']['data']
        asin = data['product']['sku']
        offers = data['offers'] + data['lowerOffers']
        for offer in offers:
            currency = offer['currencySymbol']
            price = offer['priceAfterCB']
            seller = offer['store']['name']
            item = {
                'ASIN' : asin,
                'Seller' : seller,
                'Price' : f"{currency}{price}"
            }
            print(item)
            writer.writerow(item)


    except Exception as e:
        print('Coupert box was not found or clickable')
    

    breakpoint()
    