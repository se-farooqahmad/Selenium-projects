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

def retry_operation(operation, retries=1, delay=1):
    for attempt in range(retries):
        try:
            return operation()
        except Exception as e:
            print(f"Attempt {attempt + 1} failed with error: {e}")
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                raise

def scroll(driver, scroll_pause_time=2, scroll_increment=1200):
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

    with open("LOWES_LEFTOVER_URLS.txt", "r") as f:
        urls = [line.strip() for line in f.readlines()]

    with open("product_details.csv", mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Brand", "Category", "SKU", "Product URL", "Image URL", "Model Number", "Item Number", "Description"])

        for url in urls:
            try:
                print(f"Processing URL: {url}")
                retry_operation(lambda: driver.get(url))

                try:
                    name = retry_operation(lambda: WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, ".product-brand-description"))
                    ).text)
                except Exception:  # First exception handler
                    try:
                        name = retry_operation(lambda: WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, ".description"))
                        ).text)
                    except Exception as e:  # Second exception handler
                        name = ""
                        print(f"Error extracting name: {e}")


                brand_name = name.split()[0] if name else ""

                try:
                    breadcrumb_containers = driver.find_elements(By.CSS_SELECTOR, "div.pdp-breadcrumb nav.breadcrumb-desktop ol")
                    breadcrumb_text = " / ".join(
                        [part.text for breadcrumb in breadcrumb_containers for part in breadcrumb.find_elements(By.CSS_SELECTOR, "li span.label")]
                    )
                except Exception:
                    try:
                        breadcrumb = retry_operation(lambda: WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, ".breadcrumbsWrapper nav.breadcrumb ol"))
                        ))
                        breadcrumb_text = " / ".join(
                            [element.text for element in breadcrumb.find_elements(By.CSS_SELECTOR, "li span.label")]
                        )
                    except Exception as e:
                        breadcrumb_text = ""
                        print(f"Error extracting breadcrumbs: {e}")


                try:
                    sku = driver.current_url.split("/")[-1]
                except Exception as e:
                    sku = ""
                    print(f"Error extracting SKU: {e}")

                try:
                    image_url = retry_operation(lambda: WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, ".tile-img"))
                    ).get_attribute("src"))
                except Exception:  # Fallback to another selector if the first one fails
                    try:
                        image_url = retry_operation(lambda: WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="image-container"] img'))
                        ).get_attribute("src"))
                    except Exception as e:  # If all attempts fail, log the error
                        image_url = ""
                        print(f"Error extracting image URL: {e}")


                try:
                    model_number = retry_operation(lambda: WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'item-model')]/p[contains(text(), 'Model')]")
                    )).text.split("Model #")[1].strip())
                except Exception as e:
                    model_number = ""
                    print(f"Error extracting model number: {e}")

                try:
                    item_number = retry_operation(lambda: WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//div[contains(@class,'item-model')]/p[contains(text(), 'Item')]")
                    )).text.split("Item #")[1].split("|")[0].strip())
                except Exception as e:
                    item_number = ""
                    print(f"Error extracting item number: {e}")

                scroll(driver)

                try:
                    overview_button = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//button[@class='accordion-header closed']"))
                    )
                    driver.execute_script("arguments[0].click();", overview_button)
                except Exception as e:
                    print(f"Error clicking overview button: {e}")

                try:
                    description = ""

                    # Attempt to extract the overview text if available.
                    try:
                        overview = retry_operation(lambda: WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, '.romance'))
                        ).text)
                        description += overview
                    except Exception:
                        print("Overview (romance) not found. Proceeding with specs and bullets.")

                    # Always attempt to extract bullet points regardless of overview success.
                    overview_bullets = driver.find_elements(By.CSS_SELECTOR, '.specs .bullets li p')
                    if overview_bullets:
                        overview_bullet_points = "\n".join([bullet.text for bullet in overview_bullets])
                        if description:
                            description += f"\n\n{overview_bullet_points}"
                        else:
                            description = overview_bullet_points

                except Exception as e:
                    description = ""
                    print(f"Error extracting description: {e}")

                writer.writerow([name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number, description])
                print(name, brand_name, breadcrumb_text, sku, driver.current_url, image_url, model_number, item_number, description)
                print("Data extracted and written to CSV successfully!")

            except Exception as e:
                print(f"Error processing URL {url}: {e}")
                continue

    driver.quit()

if __name__ == "__main__":
    main()
