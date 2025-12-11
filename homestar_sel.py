import json
import re
import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# from selenium.webdriver import WebElement

def create_options():
    options = Options()
    
    options.add_argument("--disable-blink-features")
    options.add_argument("--window-size=1920,1080")
    # options.add_argument("--headless=new")
    # options.add_argument("--disable-gpu")
    options.add_argument("--incognito")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-blink-features=BlockCredentialedSubresources")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    
    # preferences = {
    #     "profile.default_content_settings.images": 2,
    #     "profile.managed_default_content_settings.images": 2,
    # }

    # options.add_experimental_option("prefs", preferences)

    return options

options = create_options()
# driver = webdriver.Chrome(options=options)
# driver = webdriver.Chrome()
driver = webdriver.Chrome(options=options)
driver.get('https://homestars.com/login')
# "/html/body/div[7]/div/div/div[2]/div[1]/div/form/div[1]/input"
# "/html/body/div[7]/div/div/div[2]/div[1]/div/form/div[2]/input"
input = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "/html/body/div[7]/div/div/div[2]/div[1]/div/form/div[1]/input")))
input.click()
input.send_keys("info@meinhaus.ca")

password = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "/html/body/div[7]/div/div/div[2]/div[1]/div/form/div[2]/input")))
password.click()
password.send_keys("MHPassword_123")

breakpoint()
driver.get('https://homestars.com/dashboards/2895270-meinhaus-online-general-contractor/job_requests')
breakpoint()
try:
    while True:
        try:
            # Wait for the 'Load more' button to be clickable
            load_more = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '.conversation-list__loader [href]'))
            )
            load_more.click()
            time.sleep(2)  # Wait briefly to allow new content to load
        except:
            # Exit the loop if 'Load more' button is no longer present or clickable
            break
finally:
    pass
# Get all elements with the .task-name__link selector
product_links_elements = driver.find_elements(By.CSS_SELECTOR, '.task-name__link')

# Extract href attributes, ensuring they are not None or empty
product_links = [element.get_attribute('href') for element in product_links_elements if element.get_attribute('href')]

# Remove duplicate links
links = list(set(product_links))

fieldnames = ["Name", "Phone Number", "Address", "Task","Date","URL"]
write_file = open('output.csv', 'w', newline = '', encoding='utf-8')
writer = csv.DictWriter(write_file, fieldnames=fieldnames)

# Write the header row
writer.writeheader()
time.sleep(6)
for link in links:
    if isinstance(link, str) and link.startswith("http"):
        driver.get(link)
        # Continue with your scraping logic here
    else:
        print(f"Invalid link encountered: {link}")

        # name = driver.find_element(By.CSS_SELECTOR,'.homeowner-name').text 
    
    try:
        name_placeholder = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '.homeowner-name')))

        if name_placeholder:
            name = name_placeholder.text
        else:
            name = ''
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        name = ''
    finally:
        pass

    try:
        call = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, '.phone-call'))
                )
        call.click()
        phone = driver.find_element(By.CSS_SELECTOR,'.phone-call__number a').get_attribute('href')
        phone_number = phone.replace('tel:', '')
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        phone_number = 'N/A'
    finally:
        pass
    
    try:
        address = driver.find_element(By.CSS_SELECTOR,'.address-banner__message').text
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        address = 'N/A'
    finally:
        pass
    
    # task = driver.find_element(By.CSS_SELECTOR,'.conversation-details__task').text
    try:
        task_placeholder = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, '.conversation-details__task')))

        if task_placeholder:
            task = task_placeholder.text
        else:
            task = ''
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        task = ''
    finally:
        pass

    try:
        date_placeholder = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH,"/html/body/div[5]/div[2]/main/div/div[1]/div/div[1]/div[2]/details/summary/div[2]/div[1]/span/strong")))

        if date_placeholder:
            date = date_placeholder.text
        else:
            date = ''
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        date = ''
    finally:
        pass
    
    # date = driver.find_element(By.XPATH,"/html/body/div[5]/div[2]/main/div/div[1]/div/div[1]/div[2]/details/summary/div[2]/div[1]/span/strong").text


    writer.writerow({
        "Name": name, 
        "Phone Number": phone_number, 
        "Address": address, 
        "Task": task,
        "Date": date,
        "URL": link
    })

    print(name, phone_number,address,task,date,link)
