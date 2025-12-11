import calendar
import requests
import sqlite3
import time
from datetime import datetime

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait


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
    
    preferences = {
        # "profile.default_content_settings.images": 2,
        # "profile.managed_default_content_settings.images": 2,
    }

    options.add_experimental_option("prefs", preferences)

    return options

def refine_start_date(start_date):
    start_date_obj = datetime.strptime(start_date, "%d-%m-%Y")
    start_day,start_month,start_year = start_date.split("-")
    start_month_name = calendar.month_name[int(start_month)]
    
    return f"{start_day} {start_month_name} {start_year}"

def refine_end_date(end_date):
    end_date_obj = datetime.strptime(end_date, "%d-%m-%Y")
    end_day,end_month,end_year = end_date.split("-")
    end_month_name = calendar.month_name[int(end_month)]

    return f"{end_day} {end_month_name} {end_year}"


f = open("cities.txt", "r")
cities = [line.strip() for line in f.readlines()]
f.close()

f = open("dates.txt", "r")
start_date = f.readline().strip('\n').strip()
end_date =  f.readline().strip('\n').strip()
f.close()

options = create_options()

driver = webdriver.Chrome(options=options)

driver.get('https://www.booking.com/')

hotel_list = []
        
con = sqlite3.connect('data.db')
cur = con.cursor()
cur.execute(
    ''' CREATE TABLE IF NOT EXISTS HOTEL 
    (City,Name,Price,Review,Count)'''
)

for city in cities:
    try:
        dismiss = WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[aria-label="Dismiss sign-in info."]'))).click()
    except: 
        pass

    place_placeholder = driver.find_element(By.CSS_SELECTOR,'[placeholder="Where are you going?"]')
    place_placeholder.click()
    place_placeholder.clear()

    try:
        instance = driver.find_element(By.CSS_SELECTOR,'[data-testid="input-clear"]')
        instance.click()
    except:
        pass

    place_placeholder.send_keys(city)

    time.sleep(2)

    date_placeholder = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="searchbox-dates-container"]')))
    date_placeholder.click()
    start_date_placeholder = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, f'[aria-label="{refine_start_date(start_date)}"]')))
    start_date_placeholder.click()
    end_date_placeholder = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, f'[aria-label="{refine_end_date(end_date)}"]')))
    end_date_placeholder.click()
    submit = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[type="submit"]'))).click()

    time.sleep(5)

    filter = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-filters-item="review_score:review_score=70"]')))
    filter.click()

    time.sleep(5)

    sort = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-testid="sorters-dropdown-trigger"]')))
    sort.click()
    price = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-id="price"]')))
    price.click()

    time.sleep(5)

    title_tags = driver.find_elements(By.CSS_SELECTOR,'[data-testid="title"]')[:5]
    price_tags = driver.find_elements(By.CSS_SELECTOR,'[data-testid="price-and-discounted-price"]')[:5]
    review_tags = driver.find_elements(By.CSS_SELECTOR,'[data-testid="review-score"] .ac4a7896c7')[:5]
    review_count_tags = driver.find_elements(By.CSS_SELECTOR,'.abf093bdfe.f45d8e4c32.d935416c47')[:5]

#     variations = []

#     for title_tag, price_tag, review_tag, review_count_tag in zip(title_tags, price_tags, review_tags,review_count_tags):
#         variations.append({
#             "Hotel Name:": title_tag.text,
#             "Price per night:": price_tag.text,
#             "Review:": review_tag.text,
#             "Review count:": review_count_tag.text,
#         })
    
#     hotel_list.append({
#         "City" : city,
#         "Details" : variations
#     })

#     driver.get('https://www.booking.com/')

# print(hotel_list)
    # for title_tag, price_tag, review_tag, review_count_tag in zip(title_tags, price_tags, review_tags,review_count_tags):
    #     cur.executemany(''' INSERT INTO HOTEL (City, Name, Price, Review,Count) VALUES (?, ?, ?, ?, ?);''',[(city, title_tag,price_tag,review_tag,review_count_tag)])
    #     con.commit()
    data = []

    for title_tag, price_tag, review_tag, review_count_tag in zip(title_tags, price_tags, review_tags, review_count_tags):
        data.append((city, title_tag.text, price_tag.text, review_tag.text, review_count_tag.text))

    # Insert data into the database
    cur.executemany('''INSERT OR IGNORE INTO HOTEL (City, Name, Price, Review, Count) VALUES (?, ?, ?, ?, ?);''', data)
    con.commit()
    driver.get('https://www.booking.com/')
        
for row in cur.execute('SELECT * FROM HOTEL'):
    print(row)
