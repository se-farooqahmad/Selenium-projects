from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import time

# service = Service(executable_path="chromedriver.exe")  # Path to the chromedriver.exe file, change it
driver = webdriver.Chrome()
# driver.get("https://www.etsy.com/")
# breakpoint()
for i in range(100):
    driver.get("https://www.fordpartsoem.com/v-2021-ford-police-interceptor-utility--base--3-3l-v6-electric-gas/suspension--rear-drive-components")
    time.sleep(2)
driver.quit()