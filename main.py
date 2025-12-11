from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import time

service = Service(executable_path="chromedriver.exe")  # Path to the chromedriver.exe file, change it
driver = webdriver.Chrome(service=service)

driver.get("https://www.google.com/")
time.sleep(15)
driver.quit()