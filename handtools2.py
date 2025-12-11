import os
import csv
import json
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class HandToolsCrawler:
    def __init__(self):
        # Initialize WebDriver
        self.driver = webdriver.Chrome()  # Make sure ChromeDriver is in PATH
        self.base_url = 'https://www.homedepot.com/b/Tools-Hand-Tools/N-5yc1vZc1zg'
        
        # Output file settings
        self.output_file = 'handtools_output.csv'
        self.fieldnames = [
            'Category',
            'Brand',
            'Model',
            'Product Name',
            'Product Link',
            'Description',
            'Specification',
        ]

        # Create the CSV file and write headers
        with open(self.output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            writer.writeheader()

    def crawl(self):
        self.driver.get(self.base_url)
        
        try:
            categories = self.get_categories()
            for category in categories:
                self.driver.get(category)
                self.scrape_category()
        except Exception as e:
            print(f"Error during crawling: {e}")
        finally:
            self.driver.quit()

    def get_categories(self):
        """Extract category links from the main page."""
        try:
            category_elements = self.driver.find_elements(By.CSS_SELECTOR, '.flexible-layout__side-navigation a')
            return [elem.get_attribute('href') for elem in category_elements[1:]]
        except NoSuchElementException:
            print("No categories found.")
            return []

    def scrape_category(self):
        """Scrape products from a category page."""
        while True:
            try:
                product_links = self.get_product_links()
                for product_link in product_links:
                    self.driver.get(product_link)
                    item = self.parse_product()
                    if item:
                        self.write_to_csv(item)
                
                # Go to the next page
                next_page = self.get_next_page()
                if next_page:
                    self.driver.get(next_page)
                else:
                    break
            except Exception as e:
                print(f"Error scraping category: {e}")
                break

    def get_product_links(self):
        """Extract product links from the current page."""
        try:
            product_elements = self.driver.find_elements(By.CSS_SELECTOR, '[aria-label="Link"]')
            return [elem.get_attribute('href') for elem in product_elements]
        except NoSuchElementException:
            print("No product links found.")
            return []

    def get_next_page(self):
        """Get the link for the next page, if available."""
        try:
            next_page_element = self.driver.find_element(By.CSS_SELECTOR, '[aria-label="Skip to Next Page"]')
            return next_page_element.get_attribute('href')
        except NoSuchElementException:
            return None

    def parse_product(self):
        """Extract product details from a product page."""
        try:
            # Extract product details
            script_elements = self.driver.find_elements(By.TAG_NAME, 'script')
            script_tag = None
            for script in script_elements:
                if 'ROOT_QUERY' in script.get_attribute('innerHTML'):
                    script_tag = script.get_attribute('innerHTML')
                    break

            if not script_tag:
                print("Script containing ROOT_QUERY not found!")
                return None

            json_data_match = re.search(r'({.*})', script_tag)
            if not json_data_match:
                print("No valid JSON found in script tag!")
                return None

            json_data = json.loads(json_data_match.group(1))
            product_id = list(json_data.keys())[0]  # Extract the first key
            data = json_data[product_id]

            item = {
                'Category': data['breadcrumb']['category'] if 'breadcrumb' in data else 'N/A',
                'Brand': data['brand'] if 'brand' in data else 'N/A',
                'Model': data['model'] if 'model' in data else 'N/A',
                'Product Name': data['productName'] if 'productName' in data else 'N/A',
                'Product Link': self.driver.current_url,
                'Description': data['description'] if 'description' in data else 'N/A',
                'Specification': self.extract_specifications(data.get('specificationGroup', [])),
            }

            return item
        except Exception as e:
            print(f"Error parsing product: {e}")
            return None

    def extract_specifications(self, spec_data):
        """Convert specification data into a readable string."""
        result = []
        for group in spec_data:
            spec_title = group.get('specTitle', '')
            specifications = group.get('specifications', [])
            result.append(f"{spec_title}:")
            for spec in specifications:
                spec_name = spec.get('specName', '')
                spec_value = spec.get('specValue', '')
                result.append(f"  - {spec_name}: {spec_value}")
        return '\n'.join(result)

    def write_to_csv(self, item):
        """Write a single product's details to the CSV file."""
        try:
            with open(self.output_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.fieldnames)
                writer.writerow(item)
        except Exception as e:
            print(f"Error writing to CSV: {e}")

if __name__ == '__main__':
    crawler = HandToolsCrawler()
    crawler.crawl()