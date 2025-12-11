import json
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from scrapy.http import HtmlResponse
import csv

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

fieldnames = [
    'Category',
    'Brand',
    'Model',
    'Product Name',
    'Product Link',
    'Description',
    'Specification',
]
write_file = open('handtools_products.csv', 'w', newline = '', encoding='utf-8')
writer = csv.DictWriter(write_file, fieldnames=fieldnames)

# Write the header row
writer.writeheader()




def scroll(driver, scroll_pause_time=2, scroll_increment=1200):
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

def extract_specifications(spec_data):
    result = []

    for group in spec_data:  
        spec_title = group.get("specTitle", "") 
        specifications = group.get("specifications", [])
        result.append(f"{spec_title}:")
        for spec in specifications:
            spec_name = spec.get("specName", "")
            spec_value = spec.get("specValue", "")
            result.append(f"  - {spec_name}: {spec_value}")
        result.append("")  

    return "\n".join(result)

def parse_product(response):
    script_one_tag = response.css('#thd-helmet__script--breadcrumbStructureData::text').get()
    product_data = json.loads(script_one_tag)
    product_url = product_data['url']
    breadcrumbs = product_data['breadcrumb']['itemListElement']
    category = " / ".join(breadcrumb["item"]["name"] for breadcrumb in breadcrumbs if breadcrumb["item"]["name"] not in ["Home", "Tools"])
    some_data = response.css('#thd-helmet__script--productStructureData::text').get()
    some_product_data = json.loads(some_data)
    model = some_product_data['model']
    productID = some_product_data['productID']
    brand = some_product_data['brand']['name']

    script_tag = response.css('script:contains("ROOT_QUERY")::text').get()
    script_text = re.search(r'({.*})',script_tag)
    json_data = json.loads(script_text.group(1))
    data = json_data[f'base-catalog-{productID}']
    product_name = data['identifiers']['productLabel']
    initial = 'About This Product'
    partial_description = data['details']['description']
    highlights = data['details']['highlights']
    if isinstance(highlights, list):
        highlights = [str(highlight) for highlight in highlights]
    else:
        highlights = [str(highlights)] if highlights else []
    descriptiveAttributes = data['details']['descriptiveAttributes']
    remaining_description = "".join(descriptiveAttribute['value'] for descriptiveAttribute in descriptiveAttributes)
    latter = 'Product Information, '+'Internet # '+productID+' Model # '+model+' Store SKU # '+data['identifiers']['storeSkuNumber']+' Store SO SKU #' + data['identifiers']['specialOrderSku'] if data['identifiers']['specialOrderSku'] else None
    # description = [initial + partial_description + 'Highlights' + highlights + remaining_description + latter]
    description = (
        str(initial) +
        ' ' +
        str(partial_description) +
        ' ' +
        'Highlights' +
        ' ' +
        ''.join(highlights) + 
        ' ' +
        str(remaining_description) +
        ' ' +
        str(latter)
    )

    spec_data = data['specificationGroup']
    specifications_string = extract_specifications(spec_data)

    writer.writerow({
        'Category': category,
        'Brand': brand,
        'Model': model,
        'Product Name': product_name,
        'Product Link': product_url,
        'Description': description,
        'Specification': specifications_string,
    })

product_urls = []

# driver.get("https://www.homedepot.com/b/Tools-Hand-Tools-Hand-Tool-Sets/N-5yc1vZc22x")

# Open the file in append mode to store URLs
with open("product_urls.txt", "a", encoding="utf-8") as file:
    driver.get('https://www.homedepot.com/b/Tools-Hand-Tools/N-5yc1vZc1zg')
    product_links_elements = driver.find_elements(By.CSS_SELECTOR, '.flexible-layout__side-navigation a')
    product_links = [element.get_attribute('href') for element in product_links_elements]
    links = list(set(product_links))

    for link in links[1:]:
        driver.get(link)

        previous_page_url = None  # Track the URL of the previous page to detect when we're stuck

        while True:
            # Scroll through the current page to load all products
            scroll(driver)
            time.sleep(1)

            # Collect product links from the current page
            products = driver.find_elements(By.CSS_SELECTOR, '[aria-label="Link"]')
            for product in products:
                url = product.get_attribute("href")
                if url and url not in product_urls:
                    product_urls.append(url)

                    # Write the URL to the file
                    file.write(url + "\n")

                    # Print the URL to the console
                    print(url)
                    print(f"Collected {len(product_urls)} URLs")

            # Check for and navigate to the next page
            try:
                next_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, '[aria-label="Skip to Next Page"]'))
                )

                # Detect if we're stuck on the last page
                current_page_url = driver.current_url
                if current_page_url == previous_page_url:
                    print("Reached the last page. Exiting.")
                    break

                previous_page_url = current_page_url  # Update the tracker

                # Click the next button to proceed
                ActionChains(driver).move_to_element(next_button).click(next_button).perform()
                time.sleep(2)
            except Exception:
                print("No more pages or pagination failed.")
                break

# Print the collected product URLs
print(f"Collected {len(product_urls)} product URLs:")

driver.quit()
time.sleep(5)

for url in product_urls:
    driver.get(url)
    time.sleep(5)
    scrapy_response = HtmlResponse(url=driver.current_url, body=driver.page_source, encoding='utf-8')
    parse_product(scrapy_response)
    
driver.quit()