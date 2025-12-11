import time
import csv
import os
import json
from scrapy.http import HtmlResponse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains

def create_options():
    options = Options()
    
    options.add_argument("--disable-blink-features")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-blink-features=BlockCredentialedSubresources")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_extension('coupert.crx')

    preferences = {}
    options.add_experimental_option("prefs", preferences)

    return options

# Read product ASINs from file
with open("products.txt", "r") as f:
    products = [line.strip() for line in f.readlines()]

# Read login credentials from file
with open("login.txt", "r") as f:
    lines = f.readlines()
    email = lines[0].strip()
    password = lines[1].strip()

# Create browser options
options = create_options()
driver = webdriver.Chrome(options=options)

# Function to sign in (if needed)
def sign_in_to_coupert():
    try:
        driver.switch_to.window(driver.window_handles[-1]) 
        
        email_field = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//input[@type="email"]'))
        )
        email_field.send_keys(email)  
        
        password_field = driver.find_element(By.XPATH, '//input[@type="password"]')
        password_field.send_keys(password)  
        
        login_button = driver.find_element(By.XPATH, '//button[contains(text(),"Sign In")]')
        login_button.click()
        
        time.sleep(2)

    except Exception as e:
        print(f"An error occurred while signing in: {e}")

# Open the first product URL
driver.get(f'https://www.amazon.com/dp/{products[0]}/')
original_tab = driver.current_window_handle

# Switch to newly opened window (if applicable)
window_handles = driver.window_handles
for handle in window_handles:
    if handle != original_tab:
        driver.switch_to.window(handle)
        break

driver.close()
driver.switch_to.window(original_tab)

# sign in to coupert extension but only if required. If it requires, uncomment the below like
# sign_in_to_coupert()

# Path to CSV file
csv_file_path = 'coupert_products.csv'
file_exists = os.path.isfile(csv_file_path)

# Open CSV file
with open(csv_file_path, mode='a', newline='', encoding='utf-8') as file:
    fieldnames = ['ASIN', 'Seller', 'Price']
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    
    # Write header if the file is new
    if not file_exists:
        writer.writeheader()

    for product in products:
        driver.get(f'https://www.amazon.com/dp/{product}/')
        
        try:
            # Wait for the Coupert box to appear
            WebDriverWait(driver, 120).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#apex_desktop + div[style*='!important']")))
            box = driver.find_element(By.CSS_SELECTOR, "#apex_desktop + div[style*='!important']")
            
            # Perform the click action on Coupert box
            actions = ActionChains(driver)
            actions.move_to_element_with_offset(box, -50, 0).click().perform()
            time.sleep(2)
            
            # Switch to the newly opened tab/window
            driver.switch_to.window(driver.window_handles[-1])
            
            # Create scrapy response from the Selenium page source
            scrapy_response = HtmlResponse(url=driver.current_url, body=driver.page_source, encoding='utf-8')
            
            # Extract the JSON data from the page
            script_tag = scrapy_response.css('#__NEXT_DATA__::text').get()
            if script_tag:
                data = json.loads(script_tag)['props']['pageProps']['responseData']['data']
                asin = data['product']['sku']
                offers = data['offers'] + data['lowerOffers']
                
                for offer in offers:
                    currency = offer['currencySymbol']
                    price = offer['priceAfterCB']
                    seller = offer['store']['name']
                    item = {
                        'ASIN': asin,
                        'Seller': seller,
                        'Price': f"{currency}{price}"
                    }
                    print(item)
                    writer.writerow(item)  # Write the data to CSV

        except Exception as e:
            print(f'Error processing product {product}: {e}')
        finally:
            driver.switch_to.window(original_tab)  # Switch back to the original tab

# Close the driver
driver.quit()
