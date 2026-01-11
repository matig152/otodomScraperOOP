from .base_scraper import BaseScraper
from core.utils import SeleniumHelper
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import time

class OtodomScraper(BaseScraper):
    def __init__(self, city, offer_type, locators, headless=False):
        super().__init__(headless)
        self.city = city
        self.offer_type = offer_type
        self.loc = locators

    def scrape(self):
        self.init_driver()
        results = []
        try:
            self._open_home_page_and_accept_cookies()
            self._navigate_to_listings()

            try:
                pages_number = self._get_number_of_pages()
            except NoSuchElementException: # for single pages
                print("Znaleziono jedną stronę. Pobieranie danych...")
                return self._process_current_page()

            all_results = self._scrape_page_and_recurse(
                current_page=1,
                pages_number=pages_number,
                all_results=[]
            )

            print("Pobieranie zakończono sukcesem.")
        # except Exception:
        #     print("Wystąpił nieoczekiwany błąd podczas pobierania danych.")
        finally:
            self.quit()
        return all_results

    def _process_current_page(self):
        ul = self.driver.find_element(By.XPATH, self.loc['LISTINGS_UL_XPATH'])
        li_elements = ul.find_elements(By.TAG_NAME, 'li')
        return list(filter(None, map(self._extract_listing_info, li_elements)))

    def _open_home_page_and_accept_cookies(self):
        self.driver.get(self.loc['HOME_URL'])
        SeleniumHelper.safe_click(self.driver, self.loc['COOKIE_ACCEPT_XPATH']) # Cookies

    def _navigate_to_listings(self):
        SeleniumHelper.safe_click(self.driver, self.loc['TRANSACTION_DROPDOWN_XPATH'])
        xpath_type = self.loc['TRANSACTION_TYPE_SALE_XPATH'] if self.offer_type == "Na sprzedaż" else self.loc['TRANSACTION_TYPE_RENT_XPATH']
        SeleniumHelper.safe_click(self.driver, xpath_type)

        SeleniumHelper.safe_click(self.driver, self.loc['LOCATION_DROPDOWN_XPATH'])
        SeleniumHelper.safe_send_keys(self.driver, self.loc['LOCATION_INPUT_XPATH'], self.city)
        SeleniumHelper.safe_click(self.driver, self.loc['LOCATION_SUGGESTION_XPATH'])
        SeleniumHelper.safe_click(self.driver, self.loc['SEARCH_SUBMIT_XPATH'])

        time.sleep(5)

    def _get_number_of_pages(self):
        pagination = self.driver.find_element(By.CSS_SELECTOR, self.loc['PAGINATION_UL_CSS'])
        return int(pagination.find_elements(By.TAG_NAME, 'li')[-2].text)
    
    def _extract_listing_info(self, li_element):
        try:
            desc_text = li_element.find_element(By.CSS_SELECTOR, self.loc['DESCRIPTION_LIST_CSS']).text
            desc_parts = desc_text.split('\n')
            return [
                li_element.find_element(By.CSS_SELECTOR, self.loc['PRICE_SPAN_CSS']).text,
                desc_parts[1], # rooms
                desc_parts[3], # area
                li_element.find_element(By.TAG_NAME, 'a').get_attribute('href'),
                li_element.find_element(By.CSS_SELECTOR, self.loc['LISTING_TITLE_P_CSS']).text,
                li_element.find_element(By.CSS_SELECTOR, self.loc['LISTING_PARAGRAPH_CSS']).text
            ]
        except Exception:
            return None

    def _scrape_page_and_recurse(self, current_page, pages_number, all_results):
        print(f"Pobieranie strony {current_page} z {pages_number}...", end='\r')
        all_results.extend(self._process_current_page())

        if current_page >= pages_number:
            return all_results

        pagination = self.driver.find_element(By.CSS_SELECTOR, self.loc['PAGINATION_UL_CSS'])
        next_btn = pagination.find_elements(By.TAG_NAME, 'li')[-1]

        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn)
        time.sleep(1)
        next_btn.click()
        time.sleep(3)

        return self._scrape_page_and_recurse(
            current_page + 1,
            pages_number,
            all_results
        )
    