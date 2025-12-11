import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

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

def load_urls(file_path):
    try:
        with open(file_path, "r") as f:
            return [line.strip() for line in f.readlines()]
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return []

def save_hrefs(hrefs, file_path):
    try:
        with open(file_path, "a", encoding="utf-8") as file:
            for href in hrefs:
                file.write(href + "\n")
    except Exception as e:
        print(f"Error writing to file {file_path}: {e}")

def scrape_carousel_links(driver, url, retries=3, delay=5):
    for attempt in range(retries):
        try:
            driver.get(url)
            carousel_links = driver.find_elements(By.CSS_SELECTOR, 'a.carousel-container')
            return [link.get_attribute('href') for link in carousel_links]
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for URL: {url}. Error: {e}")
            time.sleep(delay)
    print(f"Failed to process URL after {retries} attempts: {url}")
    return []

def main():
    options = create_options()
    driver = webdriver.Chrome(options=options)

    input_file = "lowes_urls.txt"
    output_file = "lowes_hrefs.txt"

    urls = load_urls(input_file)
    if not urls:
        print("No URLs to process. Exiting.")
        driver.quit()
        return

    for url in urls:
        print(f"Processing URL: {url}")
        try:
            hrefs = scrape_carousel_links(driver, url)
            if hrefs:
                save_hrefs(hrefs, output_file)
        except Exception as e:
            print(f"Unexpected error for URL {url}: {e}")

    driver.quit()

if __name__ == "__main__":
    while True:
        try:
            main()
            break  # Exit loop if main() completes successfully
        except Exception as e:
            print(f"Critical error occurred: {e}. Retrying...")
            time.sleep(10)  # Wait before retrying
