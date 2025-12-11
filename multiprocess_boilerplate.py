import csv
import re
import os
from multiprocessing import Pool, cpu_count, Manager

from selenium.webdriver.support import expected_conditions as EC

from base import SeleniumBrowser


fieldnames = [
    'url',
    'title',
    'barcode',
    'original_price',
    'image_url',
]


def worker(idx, urls, callback, results_list):
    custom_filename = os.path.basename(__file__).split('.')[0]
    custom_filename = f'{custom_filename}_{callback}_{idx}'
    crawler = Tesco(custom_filename=custom_filename)
    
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
        num_processes = cpu_count()
        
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


if __name__ == '__main__':
    product_urls = scrape_urls_in_parallel(category_urls, 'parse_category')
    scrape_urls_in_parallel(product_urls, 'parse_product')
    
    merge_product_outputs()
    