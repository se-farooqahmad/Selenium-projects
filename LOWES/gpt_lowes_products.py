import csv
import time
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

def retry_operation(operation, retries=5, delay=5):
    for attempt in range(retries):
        try:
            return operation()
        except Exception as e:
            print(f"Attempt {attempt + 1} failed with error: {e}")
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                raise

def scroll(driver, scroll_pause_time=2, scroll_increment=1400):
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script(f"window.scrollBy(0, {scroll_increment});")
        time.sleep(scroll_pause_time)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

def main():
    options = create_options()
    driver = webdriver.Chrome(options=options)

    with open("lowes_urls.txt", "r") as f:
        urls = [line.strip() for line in f.readlines()]

    with open("product_details.csv", mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Brand", "Category", "SKU", "Product URL", "Image URL", "Model Number", "Item Number", "Description"])

        for url in urls:
            try:
                print(f"Processing URL: {url}")
                retry_operation(lambda: driver.get(url))

                name = retry_operation(lambda: WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".product-brand-description"))
                ).text)

                brand_name = name.split()[0]

                breadcrumb_containers = driver.find_elements(By.CSS_SELECTOR, "div.pdp-breadcrumb nav.breadcrumb-desktop ol")
                breadcrumb_text = " / ".join([
                    part.text for breadcrumb in breadcrumb_containers
                    for part in breadcrumb.find_elements(By.CSS_SELECTOR, "li span.label")
                ])

                sku = driver.current_url.split("/")[-1]

                image_url = retry_operation(lambda: WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".tile-img"))
                ).get_attribute("src"))

                model_number = retry_operation(lambda: WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'item-model')]/p[contains(text(), 'Model')]"))
                ).text.split("Model #")[1].strip())

                item_number = retry_operation(lambda: WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'item-model')]/p[contains(text(), 'Item')]"))
                ).text.split("Item #")[1].split("|")[0].strip())

                scroll(driver)

                overview_button = retry_operation(lambda: WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//button[@class='accordion-header closed']"))
                ))
                driver.execute_script("arguments[0].click();", overview_button)

                overview = retry_operation(lambda: WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '.romance'))
                ).text)

                overview_bullets = driver.find_elements(By.CSS_SELECTOR, '.specs .bullets li p')
                overview_bullet_points = "\n".join([bullet.text for bullet in overview_bullets])
                description = f"{overview}\n\n{overview_bullet_points}".strip()

                writer.writerow([name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number, description])
                print(name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number, description)
                print("Data extracted and written to CSV successfully!")

            except Exception as e:
                print(f"Error processing URL {url}: {e}")
                continue

    driver.quit()

if __name__ == "__main__":
    main()
