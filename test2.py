from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import googlemaps

url = 'https://www.google.com/maps/place/The+Kitchen+American+Bistro/data=!4m7!3m6!1s0x880e2cb101e395cb:0x24f963466f712005!8m2!3d41.8879014!4d-87.6313118!16s%2Fg%2F11btmqn4cy!19sChIJy5XjAbEsDogRBSBxb0Zj-SQ?authuser=0&hl=en&rclk=1'

driver = webdriver.Chrome()

# driver.get(url)
API_KEY = 'AIzaSyB04UMOaBiXAyfBFoNwA7UXtRX5syT0EnU'
gmaps = googlemaps.Client(key=API_KEY)
query = 'restaurants in New York'

# Perform a Places API text search
places = gmaps.places(query)

# Print details of each place found in the search results
for place in places['results']:
    name = place['name']
    address = place['formatted_address']
    rating = place.get('rating', 'N/A')
    print(f"Name: {name}, Address: {address}, Rating: {rating}")
# elements = driver.find_elements(By.CSS_SELECTOR,".Io6YTe")
# for element in elements:
#     print(element.text)

# element = driver.find_element(By.XPATH,'/html/body/div[2]/div[3]/div[8]/div[9]/div/div/div[1]/div[2]/div/div[1]/div/div/div[11]/div[9]/button/div/div[2]/div[1]')
# element = WebDriverWait(driver, 10).until(
#     EC.element_to_be_clickable((By.XPATH, '//button[@data-tooltip="Share"]'))
# )
# print(element.text)

# restaurant_name = driver.find_element(By.CSS_SELECTOR,'.DUwDvf.lfPIob')
# avg_rating = driver.find_element(By.CLASS_NAME,"section-star-display")
# total_reviews = driver.find_element(By.CLASS_NAME,"section-rating-term")
# address = driver.find_element(By.CSS_SELECTOR,"[data-item-id='address']")
# phone_number = driver.find_element(By.CSS_SELECTOR,"[data-tooltip='Copy phone number']")
# website = driver.find_element(By.CSS_SELECTOR,"[data-item-id='authority']")
# print(restaurant_name.text, avg_rating.text, total_reviews.text[1:-1], address.text, phone_number.text, website.text)

# Extract details from search results
# search_results = driver.find_elements(By.CLASS_NAME, "section-result")
# for result in search_results:
#     name = result.find_element(By.CLASS_NAME, "section-result-title").text
#     address = result.find_element(By.CLASS_NAME, "section-result-location").text
#     rating = result.find_element(By.CLASS_NAME, "section-result-rating").text
#     reviews = result.find_element(By.CLASS_NAME, "section-result-num-ratings").text
#     print(f"Name: {name}, Address: {address}, Rating: {rating}, Reviews: {reviews}")





