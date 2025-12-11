import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time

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

f = open("lowes_urls.txt", "r")
urls = [line.strip() for line in f.readlines()]
f.close()

try:
    for url in urls:
        driver.get(url)
        # Navigate to the product page
        driver.get('https://www.lowes.com/pd/Hillman-1-4-in-Zinc-Plated-Standard-SAE-Nylon-Insert-Lock-Nut/3058721')

        # Extract product name
        name = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".product-brand-description"))
        ).text

        # # Extract brand name
        # brand_name = WebDriverWait(driver, 10).until(
        #     EC.presence_of_element_located((By.CSS_SELECTOR, ".brand-name"))
        # ).text
        brand_name = name.split()[0]

        # Extract breadcrumbs (category)
        breadcrumb_containers = driver.find_elements(
            By.CSS_SELECTOR, "div.pdp-breadcrumb nav.breadcrumb-desktop ol"
        )
        breadcrumb_text = " / ".join([
            part.text for breadcrumb in breadcrumb_containers
            for part in breadcrumb.find_elements(By.CSS_SELECTOR, "li span.label")
        ])

        # Extract SKU from URL
        sku = driver.current_url.split("/")[-1]

        # Extract image URL
        image_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".tile-img"))
        )
        image_url = image_element.get_attribute("src")

        # Extract model number
        model_number = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'item-model')]/p[contains(text(), 'Model')]"))
        ).text.split("Model #")[1].strip()

        # Extract item number
        item_number = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'item-model')]/p[contains(text(), 'Item')]"))
        ).text.split("Item #")[1].split("|")[0].strip()
        scroll(driver)
        overview_button = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//button[@class='accordion-header closed']"))
        )

        # Use JavaScript to click the button
        driver.execute_script("arguments[0].click();", overview_button)

        overview = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '.romance'))
        ).text

        overview_bullets = driver.find_elements(By.CSS_SELECTOR, '.specs .bullets li p')
        overview_bullet_points = "\n".join([bullet.text for bullet in overview_bullets]) 

        description = f"{overview}\n\n{overview_bullet_points}".strip()     
        
        # Write data to CSV
        with open('product_details.csv', mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Name", "Brand", "Category", "SKU", "Product URL", "Image URL", "Model Number", "Item Number", "Description"])
            writer.writerow([name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number, description])

        print("Data extracted and written to CSV successfully!")

except Exception as e:
    print(f"An error occurred: {e}")

finally:
    driver.quit()
