import calendar
import requests
import sqlite3
import time
from datetime import datetime

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import pyautogui
from selenium.webdriver.common.action_chains import ActionChains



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
        # "profile.default_content_settings.images": 2,
        # "profile.managed_default_content_settings.images": 2,
    }

    options.add_experimental_option("prefs", preferences)

    return options


f = open("products.txt", "r")
products = [line.strip() for line in f.readlines()]
f.close()


options = create_options()

driver = webdriver.Chrome(options=options)

# driver.get('https://www.google.com/')

extension_url = 'https://chromewebstore.google.com/detail/coupert-automatic-coupon/mfidniedemcgceagapgdekdbmanojomk'
driver.get(extension_url)
driver.maximize_window()

# Wait for the page to load
time.sleep(5)  # Adjust time as needed

actions = ActionChains(driver)
try:
    # Find the "Add to Chrome" button
    add_to_chrome_button = driver.find_element(By.XPATH, '//button[span[contains(text(),"Add to Chrome")]]')
    
    # Click the "Add to Chrome" button
    add_to_chrome_button.click()
    
    time.sleep(8)
    pyautogui.press('tab', presses=1)
    time.sleep(1)
    
    # Use PyAutoGUI to press Enter to confirm "Add to Extension"
    pyautogui.press('enter')
    
    # Wait for the "Add Extension" confirmation dialog
    # Wait for the extension to finish installing
    time.sleep(20)
    
    # Access the extension through the toolbar
    # Note: You may need to locate the correct XPath or CSS selector for the extension icon in the toolbar.
    # This part often requires trial and error.
    extension_button = WebDriverWait(driver, timeout=50).until(EC.element_to_be_clickable(By.XPATH, '//path_to_extension_icon'))
    extension_button.click()

except Exception as e:
    print(f"An error occurred: {e}")

# Wait to observe the added extension
time.sleep(5)

for product in products:
    # try:
    #     dismiss = WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[aria-label="Dismiss sign-in info."]'))).click()
    # except: 
    #     pass
    driver.get(f'https://www.amazon.com/dp/{product}/')
    breakpoint()
    