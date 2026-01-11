from abc import ABC, abstractmethod
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

class BaseScraper(ABC):
    def __init__(self, headless=True):
        self.options = Options()
        if headless:
            self.options.add_argument("--headless=new")
        self.driver = None

    def init_driver(self):
        self.driver = webdriver.Chrome(options=self.options)
        self.driver.set_window_size(1200, 800)

    @abstractmethod
    def scrape(self, city, offer_type):
        pass

    def quit(self):
        if self.driver:
            self.driver.quit()