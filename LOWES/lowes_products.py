import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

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

try:
    # Navigate to the product page
    driver.get('https://www.lowes.com/pd/Hillman-1-4-in-Zinc-Plated-Standard-SAE-Nylon-Insert-Lock-Nut/3058721')

    # Extract product name
    name = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".product-brand-description"))
    ).text

    # Extract brand name
    brand_name = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".brand-name"))
    ).text

    # Extract breadcrumbs (category)
    breadcrumb_containers = driver.find_elements(
        By.CSS_SELECTOR, "div.pdp-breadcrumb nav.breadcrumb-desktop ol"
    )
    breadcrumb_text = ""
    for breadcrumb in breadcrumb_containers:
        breadcrumb_parts = breadcrumb.find_elements(By.CSS_SELECTOR, "li span.label")
        breadcrumb_text = " / ".join([part.text for part in breadcrumb_parts])

    # Extract SKU from URL
    sku = driver.current_url.split("/")[-1]

    # Extract image URL
    image_element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".tile-img"))
    )
    image_url = image_element.get_attribute("src")

    # Extract model number
    model_number = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[@class='item-model']/p[contains(text(), 'Model') and @aria-hidden='true']"))
    ).text.split("Model #")[1].strip()

    # Extract item number
    item_number = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[@class='item-model']/p[contains(text(), 'Item') and @aria-hidden='true']"))
    ).text.split("Item #")[1].split("|")[0].strip()

    print(name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number)

    # Write data to CSV
    with open('product_details.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Brand", "Category", "SKU", "Product URL","Image URL","Model Number", "Item Number"])
        writer.writerow([name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number])

    print("Data extracted and written to CSV successfully!")

except Exception as e:
    print(f"An error occurred: {e}")

finally:
    driver.quit()
