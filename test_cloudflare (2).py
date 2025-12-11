import csv
import re
import random
import math
import multiprocessing as mp
import time
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool, cpu_count, Manager

from selenium.webdriver.support import expected_conditions as EC

from base import SeleniumBrowser, By, Keys, ActionChains
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import logging

fieldnames=['Name','Phone','URL']
class TestCloudflare(SeleniumBrowser):
    def __init__(self, custom_filename=None, *args, **kwargs):
        filename = custom_filename or os.path.basename(__file__).split('.')[0]
        super().__init__(filename, fieldnames=fieldnames, use_manager=True, **kwargs)
        self.actions = ActionChains(self.driver)
    
    def check_and_solve_captcha(self, link):
        if not self.get_element("//script[contains(@src, 'challenges.cloudflare.com')]", by=By.XPATH):
            return
        
        # breakpoint()
        # self.actions.key_down(Keys.COMMAND).send_keys('t').key_up(Keys.COMMAND).perform()
        self.actions.send_keys(Keys.CONTROL + 'l').perform()
        
        self.wait(4)
        self.actions.send_keys(Keys.TAB).perform()
        self.actions.send_keys(Keys.TAB).perform()
        self.actions.send_keys(Keys.TAB).perform()
        self.actions.send_keys(Keys.SPACE).perform()
        self.wait(3)
        
        self.driver.execute_script(f'window.open("{link}","New Tab");') # open page in new tab
        self.wait(4)
        self.driver.switch_to.window(window_name=self.driver.window_handles[-1])
        self.actions.send_keys(Keys.TAB).perform()
        self.actions.send_keys(Keys.TAB).perform()
        self.actions.send_keys(Keys.TAB).perform()
        self.actions.send_keys(Keys.SPACE).perform()
        time.sleep(10) # wait until page has loaded
        breakpoint()
        
        self.driver.switch_to.window(window_name=self.driver.window_handles[0])   # switch to first tab
        self.driver.close() # close first tab
        self.driver.switch_to.window(window_name=self.driver.window_handles[0] )  # switch back to new tab
        if self.get_element("//script[contains(@src, 'challenges.cloudflare.com')]", by=By.XPATH):
            raise Exception()
    
    
    def read_last_url(self):
        with open('./input/visited.txt', 'r') as page_file:
            return page_file.read() or None

    def parse(self, url):
        urls = []
        retries = 0

        last_url = self.read_last_url() or url
        if last_url:
            self.driver.get(last_url)

        while True or retries <  15:
            try:
                last_url = self.driver.current_url
                self.check_and_solve_captcha(last_url)

                urls.extend([link.get_attribute('href') for link in self.get_elements('a[title*="Profile for"]')])
                
                self.special_wait('[title="Next Page"]')
                next_page = self.get_element('[title="Next Page"]')
                
                if not next_page:
                    break
                
                next_page.click()
            except:
                self.driver.quit()
                self.initialise_chromium_webdriver(False)
                self.driver.get(last_url)
                print('Retrying...')
                retries += 1
        
        p_writer = csv.DictWriter(open('./output/p_urls.csv', 'a+'), fieldnames=['url'])
        p_writer.writeheader()

        [p_writer.writerow({'url': url}) for url in urls]

        with open('./input/visited.txt', 'w') as page_file:
            page_file.write(last_url)

        return urls

    def parse_product(self, url, results_list):
        # while True:
        try:
            self.driver.get(url)
            self.check_and_solve_captcha(url)
            
            name = self.get_element('.page-header h1', text = True)
            phone = self.get_element('[itemprop="telephone"]', text = True)
            clean_name = " ".join(name.split()).strip() if name else ''
            clean_phone = " ".join(phone.split()).strip() if phone else ''
            
            self.output_file.writerow({
                'URL' : url,
                'Name': clean_name,
                'Phone': clean_phone,
            })
            return True
        except:
            self.driver.quit()
            self.initialise_chromium_webdriver(False)
            print(f'ERROR: Could not parse URL:\n{url}')
            return False



def worker(idx, urls, callback, results_list):
    custom_filename = os.path.basename(__file__).split('.')[0]
    custom_filename = f'{custom_filename}_{callback}_{idx}'
    crawler = TestCloudflare(custom_filename=custom_filename)
    
    for url in urls:
        try:
            method = getattr(crawler, callback)
            method(url, results_list)
        except Exception as e:
            crawler.printlog(e)
        
    crawler.driver.quit()
    del crawler
    
    
def scrape_urls_in_parallel(urls, callback, num_processes=None):
    if num_processes is None:
        # num_processes = cpu_count()
        num_processes = 3
        
    chunk_size = len(urls) // num_processes
    chunk_size = 1 if not chunk_size else chunk_size
    url_chunks = [urls[i:i + chunk_size] for i in range(0, len(urls), chunk_size)]

    with Manager() as manager:
        results_list = manager.list() 

        with Pool(num_processes) as pool:
            pool.starmap(worker, [(idx, chunk, callback, results_list) for idx, chunk in enumerate(url_chunks)])
        
        return list(results_list)


def merge_product_outputs():
    base_path = './output/'
    
    filename = os.path.basename(__file__).split('.')[0]
    final_output = csv.DictWriter(open(f"{base_path}{filename}.csv", 'w'), fieldnames=fieldnames)
    final_output.writeheader()
    
    for _file in os.listdir(base_path):
        # if this file is not for this crawler, skip it
        if filename not in _file or _file == f'{filename}.csv':
            continue
        
        file_path = f'{base_path}{_file}'
        # if this file is not a products file (it is a category file), just delete it
        if 'product' not in _file:
            os.remove(file_path)
            continue
            
        with open(file_path) as r_file:
            rows = csv.DictReader(r_file)
            [final_output.writerow(row) for row in rows]
        
        os.remove(file_path)


def read_scraped_urls():
    reader = csv.DictReader(open('./output/p_urls.csv', 'r'))
    return [row['url'] for row in reader]


if __name__ == '__main__':
    crawler = TestCloudflare()
    try:
        product_urls = read_scraped_urls()
        # product_urls = crawler.parse(f'https://npidb.org/organizations/agencies/home-health_251e00000x/')
        
        for url in product_urls:
            if not crawler.parse_product(url, []):
                product_urls.append(url)
            
        crawler.driver.quit()
        
        # scrape_urls_in_parallel(product_urls, 'parse_product')    
        # merge_product_outputs()
    except Exception as e:
        print(e)
        crawler.driver.quit()

    
    