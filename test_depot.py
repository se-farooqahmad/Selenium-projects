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
write_file = open('handtools.csv', 'w', newline = '', encoding='utf-8')
writer = csv.DictWriter(write_file, fieldnames=fieldnames)

# Write the header row
writer.writeheader()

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

# url = 'https://www.homedepot.com/p/Husky-Mechanics-Tool-Set-270-Piece-H270MTSQ223/323565221'
f = open("product_urls.txt", "r")
product_urls = [line.strip() for line in f.readlines()]
f.close()
for url in product_urls:
    driver.get(url)
    time.sleep(2)
    scrapy_response = HtmlResponse(url=driver.current_url, body=driver.page_source, encoding='utf-8')
    parse_product(scrapy_response)

driver.quit()