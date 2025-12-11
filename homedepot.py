import json
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait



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


def scroll(driver, scroll_pause_time=2, scroll_increment=1200):
    """
    Scrolls down a webpage to cover larger areas with each scroll, ensuring dynamic content loads.
    
    Args:
        driver (WebDriver): The Selenium WebDriver instance.
        scroll_pause_time (float): Time to pause between scrolls (in seconds).
        scroll_increment (int): Pixels to scroll down at each step.
    """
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

driver = webdriver.Chrome(options=options)

# driver.get('https://www.homedepot.com/b/Tools-Hand-Tools/N-5yc1vZc1zg')
# product_links_elements = driver.find_elements(By.CSS_SELECTOR,'.flexible-layout__side-navigation a')
# product_links = [element.get_attribute('href') for element in product_links_elements]
# links = list(set(product_links))
# for link in links[1:]:
#     driver.get(link)

driver.get("https://www.homedepot.com/b/Tools-Hand-Tools-Hand-Tool-Sets/N-5yc1vZc22x")
for i in range(3):
    scroll(driver)
    time.sleep(1)
product_urls = []
products = driver.find_elements(By.CSS_SELECTOR, '[aria-label="Link"]')
for product in products:
    url = product.get_attribute("href")
    if url and url not in product_urls:
        product_urls.append(url)

breakpoint()
next_button = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.CSS_SELECTOR, '[aria-label="Skip to Next Page"]'))
)
ActionChains(driver).move_to_element(next_button).click(next_button).perform()

