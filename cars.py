import csv
import time
import json
import re
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup

def create_options():
    options = Options()
    options.add_argument("--disable-blink-features")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--incognito")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-blink-features=BlockCredentialedSubresources")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    preferences = {
        "profile.default_content_settings.images": 2,
    }

    options.add_experimental_option("prefs", preferences)

    return options

options = create_options()
driver = webdriver.Chrome(options=options)
driver.get('https://www.google.com/maps/@31.5434822,74.2766182,15z?entry=ttu')
search_area = driver.find_element(By.ID, 'searchboxinput')
api_key = 'AIzaSyB04UMOaBiXAyfBFoNwA7UXtRX5syT0EnU'
places = []

def search_place(name, address, api_key):
    endpoint = 'https://maps.googleapis.com/maps/api/place/findplacefromtext/json'
    params = {
        'input': f'{name} {address}',
        'inputtype': 'textquery',
        'fields': 'place_id',
        'key': api_key
    }
    response = requests.get(endpoint, params=params)
    data = response.json()
    return data

def get_place_details(place_id, api_key):
    endpoint = 'https://maps.googleapis.com/maps/api/place/details/json'
    params = {
        'place_id': place_id,
        'fields': 'name,formatted_address,formatted_phone_number,website,rating,reviews,opening_hours',
        'key': api_key
    }
    response = requests.get(endpoint, params=params)
    data = response.json()
    return data

keywords = ['Restaurants, Chicago', 'clothing, Lahore']

for keyword in keywords:
    search_area.send_keys(keyword)
    search_area.send_keys(Keys.ENTER)
    time.sleep(5)
    driver.find_element(By.CSS_SELECTOR,'.L1xEbb h1').click()
    divSideBar = driver.find_element(By.CSS_SELECTOR, f"div[aria-label='Results for {keyword}']")
    keepScrolling = True
    while keepScrolling:
        divSideBar.send_keys(Keys.PAGE_DOWN)
        time.sleep(0.5)
        divSideBar.send_keys(Keys.PAGE_DOWN)
        time.sleep(0.5)
        html = driver.find_element(By.TAG_NAME, "html").get_attribute('outerHTML')
        if "You've reached the end of the list." in html:
            keepScrolling = False

    website_parsed_html = BeautifulSoup(driver.page_source, "html.parser")

    for link in website_parsed_html.select('.hfpxzc'):
        href_url = link.get('href')
        driver.get(href_url)
        name = driver.find_element(By.CSS_SELECTOR,'.DUwDvf.lfPIob').text
        address = driver.find_element(By.CSS_SELECTOR,'.Io6YTe').text
        search_results = search_place(name, address, api_key)
        if 'candidates' in search_results and search_results['candidates']:
            place_id = search_results['candidates'][0]['place_id']
            place_details = get_place_details(place_id, api_key)
            places.append(place_details)
        else:
            print("Place not found.")

    driver.get('https://www.google.com/maps/@31.5434822,74.2766182,15z?entry=ttu')
    search_area = driver.find_element(By.ID, 'searchboxinput')
    search_area.click()
    time.sleep(2)

with open('./places.csv', 'w') as file:
    writer = csv.DictWriter(file, list(places[0].keys()))
    writer.writeheader()
    for place in places:
        writer.writerow(place)
