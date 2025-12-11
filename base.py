import csv
import dotenv
import os
import random
import time
import pathlib

from scrapy.http import HtmlResponse

import undetected_chromedriver as uc
from seleniumwire import webdriver as wiredriver
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService

from webdriver_manager.chrome import ChromeDriverManager


dotenv.load_dotenv()


class SeleniumBrowser():
    def __init__(
        self, filename, 
        use_seleniumwire=False, use_proxies=False, 
        load_extensions=True, disable_images=False,
        use_headless_new=False, use_normal=True, start_maximised=False, 
        fieldnames=[], use_undetected=False, file_mode='w', use_manager=False
        ):
        self.start_maximised = start_maximised
        self.use_headless_new = use_headless_new
        self.use_normal = use_normal
        self.use_seleniumwire = use_seleniumwire
        self.disable_images = disable_images
        self.load_extensions = load_extensions
        self.use_undetected = use_undetected
        self.use_manager = use_manager
        
        os.makedirs(f'./logs/{filename}', exist_ok=True)
        os.makedirs(f'./output/{filename}', exist_ok=True)
        
        self.log_file = open(f'./logs/{filename}/{filename}.log', file_mode)
        
        if fieldnames:
            self.output_file = csv.DictWriter(open(f'./output/{filename}/{filename}.csv', file_mode), fieldnames=fieldnames)
            if file_mode == 'w':
                self.output_file.writeheader()
        
        self.initialise_chromium_webdriver(use_proxies)
  
    def create_options(self) -> Options:
        options = Options()
        
        options.add_argument("--disable-blink-features")
        options.add_argument("--window-size=1920,1080")
        if self.use_headless_new:
            options.add_argument("--headless=new")
        elif not self.use_normal:
            options.add_argument("--headless")

        # options.add_argument("--disable-gpu")
        options.add_argument("--incognito")
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        # options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-blink-features=BlockCredentialedSubresources")
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--disable-notifications")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-webgl")
        
        prefs = {}
        if self.disable_images:
            prefs.update({
                "profile.default_content_settings.images": 2,
                "profile.managed_default_content_settings.images": 2,
            })
        options.add_experimental_option("prefs", prefs)
        
        # if self.load_extensions:
        #     extensions = [
        #         "ublock-origin.crx",
        #         "buster.crx",
        #     ]
        #     for extension in extensions:
        #         options.add_extension(os.path.join("binaries", extension))

        return options

    def initialise_chromium_webdriver(self, use_proxies):
        options = self.create_options()
        if use_proxies:
            proxies = self.chrome_proxy()
            self.driver = wiredriver.Chrome(
                options=options,
                seleniumwire_options=proxies
            )
        elif self.use_manager:
            self.driver = webdriver.Chrome(
                service=ChromeService(ChromeDriverManager().install()),
                options=options
            )
        elif self.use_undetected:
            self.driver = uc.Chrome()
        elif self.use_seleniumwire:
            self.driver = wiredriver.Chrome(
                options=options
            )
        else:    
            self.driver = webdriver.Chrome(
                options=options
            )
        
        if self.start_maximised:
            self.driver.maximize_window()
        self.actions = ActionChains(self.driver)
    
    def chrome_proxy(self):
        if not self.proxies_list:
            user = os.environ['PROXY_USERNAME']
            password = os.environ['PROXY_PASSWORD']
            endpoint = os.environ['PROXY_ENDPOINT']
        else:
            endpoint, user, password = random.choice(self.proxies_list).rsplit(':', 2)
        
        wire_options = {
            "proxy": {
                "http": f"http://{user}:{password}@{endpoint}",
                "https": f"http://{user}:{password}@{endpoint}",
            }
        }

        return wire_options
     
    def wait(self, min, max=None):
        if not max:
            max = min
        time.sleep(random.randint(min, max))

    def get_element(self, css_xpath, obj=None, by=By.CSS_SELECTOR, text=False, attr=False):
        if not obj:
            obj = self.driver
        
        result = None
        
        try:
            result = obj.find_element(by, css_xpath)
        except:
            if text:
                return ""
            
            return result
        
        if result and attr:
            return result.get_attribute(attr)
        
        if result and text:
            return result.text
        
        return result
    
    def get_elements(self, css_xpath, obj=None, by=By.CSS_SELECTOR):
        if not obj:
            obj = self.driver
        
        try:
            return obj.find_elements(by, css_xpath)
        except:
            return []      
    
    def clean(self, list_or_str):
        if isinstance(list_or_str, list):
            return [self.clean(item) for item in list_or_str]
    
        return list_or_str.strip().replace('\xa0', ' ').replace('\n', ' ')

    def special_wait(self, css_or_xpath, obj=None, by=By.CSS_SELECTOR, timeout=10, ec=EC.visibility_of_element_located):
        if not obj:
            obj = self.driver
            
        try:
            WebDriverWait(obj, timeout).until(
                ec((by, css_or_xpath))
            )
            return True
        except:
            return False
    
    def scroll_down(self, element=None, by=By.XPATH, css_xpath='', scroll_wait=3):
        if not element:
            results = self.driver.find_elements(by, css_xpath)
        else:
            results = [element]
        
        self.actions.move_to_element(results[-1]).perform()
        self.driver.execute_script(
            "return arguments[0].scrollIntoView({block: 'center', inline: 'nearest'})", 
            results[-1]
        )
        self.wait(scroll_wait)
    
    def scroll_to_end(self, element=None, times=True, scroll_delay=3):
        if not element:
            scroll_script = 'document.body'
            window_script = 'window'
        else:
            window_script, scroll_script = 'arguments[0]', 'arguments[0]'
        # Scroll to the end of the section repeatedly to load more content
        last_height = self.driver.execute_script(f"return {scroll_script}.scrollHeight;", element)

        while times:
            self.driver.execute_script(f"{window_script}.scrollTo(0, {scroll_script}.scrollHeight);", element)
            time.sleep(scroll_delay)  # Adjust the delay as needed
            
            new_height = self.driver.execute_script(f"return {scroll_script}.scrollHeight;", element)
            if new_height == last_height:
                break
            last_height = new_height
            
            if type(times) == int:
                times -= 1
                print(times)

    def printlog(self, msg):
        print(msg)
        self.log_file.write(f"{msg}\n")
        
    def solve_captcha(self):
        if not self.special_wait('[title="reCAPTCHA"]', timeout=30):
            return
        
        self.wait(1)
        frame = self.get_element('[title="reCAPTCHA"]')
        self.driver.switch_to.frame(frame)

        # Clicking on captcha checkbox
        captcha_box = '//*[@class="recaptcha-checkbox-border"]'
        self.special_wait(captcha_box, by=By.XPATH, timeout=30)
        captcha_box = self.get_element(captcha_box, by=By.XPATH)
        self.actions.click(captcha_box).perform()
        self.wait(3)
        
        try:
            # Solve Challenge!
            self.driver.switch_to.default_content()
            frame_2 = self.get_element('//*[contains(@title, "recaptcha challenge expires")]', by=By.XPATH)
            self.driver.switch_to.frame(frame_2)
            captcha_exists = True
            while captcha_exists:
                self.get_element("//*[contains(@class, 'help-button-holder')]", by=By.XPATH).click()
                self.wait(2)
                try:
                    captcha_reload = "#recaptcha-reload-button"
                    self.special_wait(captcha_reload, timeout=10)
                    self.get_element(captcha_reload).click()
                    self.wait(4)
                except:
                    captcha_exists=False
        except:
            pass
        
        if self.special_wait('#reset-button'):
            print('Retrying captcha solving!')
            self.get_element('#reset-button').click()
            self.driver.switch_to.default_content()
            
            return self.solve_captcha()
        
        self.driver.switch_to.default_content()
    
    def solve_cloudflare(self):
        self.special_wait('[title*="Cloudflare"]', timeout=30)
        
        frame = self.get_element('[title*="Cloudflare"]')
        self.driver.switch_to.frame(frame)
        
        self.wait(3)
        captcha_box_css = '#challenge-stage input[type="checkbox"]'
        # self.special_wait(captcha_box_css, timeout=3, ec=EC.element_to_be_clickable)
        breakpoint()
        self.get_element(captcha_box_css).click()
        
        captcha_box = self.get_element(captcha_box_css)
        # self.actions.move_to_element_with_offset(captcha_box, 1.11, -1.36).perform()
        # self.actions.send_keys_to_element(captcha_box, Keys.SPACE).perform()
        # self.actions.move_to_element(captcha_box).perform()
        # self.actions.click().perform()
        
        self.wait(15)
        self.driver.switch_to.default_content()

    def scrapy_response(self, url=None, body=None):
        if not url:
            url = self.driver.current_url
        
        if not body:
            body = self.driver.page_source
            
        return HtmlResponse(url=url, body=body, encoding='utf-8')
