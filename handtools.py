from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import csv
import os
from datetime import datetime

class HandToolsCrawler:
    def __init__(self):
        self.driver = webdriver.Chrome()  # Use the appropriate WebDriver for your browser
        self.base_url = 'https://www.homedepot.com/b/Tools-Hand-Tools/N-5yc1vZc1zg'
        self.fieldnames = [
            'Category',
            'Brand',
            'Model',
            'Product Name',
            'Product Link',
            'Description',
            'Specification',
        ]
        todays_date = datetime.now().strftime('%d%m%Y')
        filename = os.path.basename(__file__).split('.')[0]
        self.output_file = f'./output/{filename}-{todays_date}-fullsheet.csv'
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        with open(self.output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            writer.writeheader()

    def extract_specifications(self, spec_data):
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

    def parse_product(self):
        script_one_tag = self.driver.find_element(By.ID, 'thd-helmet__script--breadcrumbStructureData').get_attribute('textContent')
        product_data = json.loads(script_one_tag)
        product_url = product_data['url']
        breadcrumbs = product_data['breadcrumb']['itemListElement']
        category = " / ".join(breadcrumb["item"]["name"] for breadcrumb in breadcrumbs if breadcrumb["item"]["name"] not in ["Home", "Tools"])
        
        some_data = self.driver.find_element(By.ID, 'thd-helmet__script--productStructureData').get_attribute('textContent')
        some_product_data = json.loads(some_data)
        model = some_product_data['model']
        productID = some_product_data['productID']
        brand = some_product_data['brand']['name']

        # script_tag = self.driver.find_element(By.XPATH, '//script[contains(text(), "ROOT_QUERY")]').get_attribute('textContent')
        # script_text = json.loads(script_tag)
        # data = script_text[f'base-catalog-{productID}']
        try:
            script_elements = driver.find_elements(By.TAG_NAME, "script")
            script_tag = None
            for script in script_elements:
                if "ROOT_QUERY" in script.get_attribute("innerHTML"):
                    script_tag = script.get_attribute("innerHTML")
                    break

            if not script_tag:
                print("Script containing ROOT_QUERY not found!")
                return None

            json_data_match = re.search(r'({.*})', script_tag)
            if not json_data_match:
                print("No valid JSON found in script tag!")
                return None

            json_data = json.loads(json_data_match.group(1))
            data = json_data[f'base-catalog-{productID}']
            # Process the data...
        except Exception as e:
            print(f"An error occurred while parsing product: {e}")
            return None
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
        latter = f'Product Information, Internet # {productID} Model # {model} Store SKU # {data["identifiers"]["storeSkuNumber"]} Store SO SKU # {data["identifiers"].get("specialOrderSku", "N/A")}'
        
        description = (
            f"{initial} {partial_description} Highlights {' '.join(highlights)} {remaining_description} {latter}"
        )

        spec_data = data['specificationGroup']
        specifications_string = self.extract_specifications(spec_data)

        return {
            'Category': category,
            'Brand': brand,
            'Model': model,
            'Product Name': product_name,
            'Product Link': product_url,
            'Description': description,
            'Specification': specifications_string,
        }

    def crawl(self):
        self.driver.get(self.base_url)
        links = self.driver.find_elements(By.CSS_SELECTOR, '.flexible-layout__side-navigation a')
        category_links = [link.get_attribute('href') for link in links[1:]]

        for link in category_links:
            self.driver.get(link)
            while True:
                product_links = self.driver.find_elements(By.CSS_SELECTOR, '[aria-label="Link"]')
                for product_link in product_links:
                    product_url = product_link.get_attribute('href')
                    self.driver.get(product_url)
                    item = self.parse_product()
                    self.write_to_csv(item)
                
                try:
                    next_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, '[aria-label="Skip to Next Page"]'))
                    )
                    next_button.click()
                except:
                    break

    def write_to_csv(self, item):
        with open(self.output_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            writer.writerow(item)

    def close(self):
        self.driver.quit()

if __name__ == '__main__':
    crawler = HandToolsCrawler()
    try:
        crawler.crawl()
    finally:
        crawler.close()
