from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import requests
import time
import json
import re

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
        "profile.default_content_settings.images": 2,
        # "profile.managed_default_content_settings.images": 2,
    }

    options.add_experimental_option("prefs", preferences)

    return options

options = create_options()

driver = webdriver.Chrome(options=options)

driver.get('https://www.google.com/maps/@31.5434822,74.2766182,15z?entry=ttu')

search_area = driver.find_element(By.ID, 'searchboxinput')
search_area.click()
time.sleep(2)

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

    divSideBar=driver.find_element(By.CSS_SELECTOR,f"div[aria-label='Results for {keyword}']")

    keepScrolling=True
    while(keepScrolling):
        divSideBar.send_keys(Keys.PAGE_DOWN)
        time.sleep(0.5)
        divSideBar.send_keys(Keys.PAGE_DOWN)
        time.sleep(0.5)
        html =driver.find_element(By.TAG_NAME, "html").get_attribute('outerHTML')

        if(html.find("You've reached the end of the list.")!=-1):
            keepScrolling=False

    website_parsed_html = BeautifulSoup(driver.page_source,"html.parser")
    
    for link in website_parsed_html.select('.hfpxzc'):
        href_url = link.get('href')
        driver.get(href_url)

        name = driver.find_element(By.CSS_SELECTOR,'.DUwDvf.lfPIob').text
        address = driver.find_element(By.CSS_SELECTOR,'.Io6YTe').text

        search_results = search_place(name, address, api_key)

        # Extract the Place ID
        if 'candidates' in search_results and search_results['candidates']:
            place_id = search_results['candidates'][0]['place_id']
            # Fetch detailed information about the place using the Place ID
            place_details = get_place_details(place_id, api_key)
            # print(place_details)
            places.append(place_details)
        else:
            print("Place not found.")

    driver.get('https://www.google.com/maps/@31.5434822,74.2766182,15z?entry=ttu')
    search_area = driver.find_element(By.ID, 'searchboxinput')
    search_area.click()
    time.sleep(2)
        
file = open('./places.csv','w')
writer = csv.DictWriter(file, list(place[0].keys()))
writer.writeheader()

for place in places:
    writer.writerow(place)

        # print(href_url)
        # href_reponse = requests.get(href_url)
        # parsed_html = BeautifulSoup(href_reponse.content,"html.parser")
        # name_css = '.DUwDvf.lfPIob'
        
        # name_element = parsed_html.select_one(name_css)
        # if name_element:
        #     name = name_element.get_text()
        # else:
        #     name = "Name not found"  # or any other default value or action
        # print(name)
    # links = driver.find_elements(By.CSS_SELECTOR,'.hfpxzc')
    # for link in links:
    #     link.click()
    #     time.sleep(4)
    # search_area = driver.find_element(By.ID, 'searchboxinput')
    # search_area.click()
    # search_area.send_keys('Restaurants, chicago')
    # search_area.send_keys(Keys.ENTER)
    # time.sleep(5)
    # driver.find_element(By.CSS_SELECTOR,'.L1xEbb h1').click()
    # # end = driver.find_element(By.XPATH,'/html/body/div[1]/div[3]/div[8]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[1]/div[1]/div[247]/div/p/span/span')
    # # driver.execute_script("arguments[0].scrollIntoView();",end)
    # prev_height = -1
    # max_scrolls = 100
    # scroll_count = 0

    # while scroll_count < max_scrolls:
    #     driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    #     time.sleep(1)  # give some time for new results to load
    #     new_height = driver.execute_script("return document.body.scrollHeight")
    #     if new_height == prev_height:
    #         break
    #     prev_height = new_height
    #     scroll_count += 1

    # # Collect all loaded data
    # elements = WebDriverWait(driver, 10).until(EC.presence_of_all_elements_located((By.CLASS_NAME, "/html/body/div[1]/div[3]/div[8]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[1]/div[1]/div[247]/div/p/span/span")))
    # print(elements.text)