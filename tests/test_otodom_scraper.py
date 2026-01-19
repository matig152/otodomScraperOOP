import pytest
from unittest.mock import MagicMock, patch

from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

from scrapers.otodom_scraper import OtodomScraper

# Set up a scraper instance with a mocked driver and test locators
@pytest.fixture
def scraper():
    locators = {
        "HOME_URL": "http://test",
        "COOKIE_ACCEPT_XPATH": "//cookie",
        "TRANSACTION_DROPDOWN_XPATH": "//trans",
        "TRANSACTION_TYPE_SALE_XPATH": "//sale",
        "TRANSACTION_TYPE_RENT_XPATH": "//rent",
        "LOCATION_DROPDOWN_XPATH": "//loc",
        "LOCATION_INPUT_XPATH": "//input",
        "LOCATION_SUGGESTION_XPATH": "//suggestion",
        "SEARCH_SUBMIT_XPATH": "//search",
        "PAGINATION_UL_CSS": "ul.pagination",
        "LISTINGS_UL_XPATH": "//ul",
        "DESCRIPTION_LIST_CSS": ".desc",
        "PRICE_SPAN_CSS": ".price",
        "LISTING_TITLE_P_CSS": ".title",
        "LISTING_PARAGRAPH_CSS": ".para",
    }

    scraper = OtodomScraper(
        city="Warszawa",
        offer_type="Na sprzedaż",
        locators=locators,
        headless=True,
    )

    scraper.driver = MagicMock()
    return scraper

# Test if the scraper correctly opens the homepage and interacts with the cookie consent button
@patch("scrapers.otodom_scraper.SeleniumHelper.safe_click")
def test_open_home_page_and_accept_cookies(mock_safe_click, scraper):
    scraper._open_home_page_and_accept_cookies()

    scraper.driver.get.assert_called_once_with(scraper.loc["HOME_URL"])
    mock_safe_click.assert_called_once_with(
        scraper.driver,
        scraper.loc["COOKIE_ACCEPT_XPATH"]
    )

# Test search navigation flow, clicks and location input
@patch("scrapers.otodom_scraper.time.sleep")
@patch("scrapers.otodom_scraper.SeleniumHelper.safe_click")
@patch("scrapers.otodom_scraper.SeleniumHelper.safe_send_keys")
def test_navigate_to_listings(mock_send_keys, mock_click, mock_sleep, scraper):
    scraper._navigate_to_listings()

    assert mock_click.call_count == 5
    mock_send_keys.assert_called_once_with(
        scraper.driver,
        scraper.loc["LOCATION_INPUT_XPATH"],
        scraper.city
    )

# Test getting total number of pages from pagination
def test_get_number_of_pages(scraper):
    pagination = MagicMock()
    li1 = MagicMock(text="1")
    li2 = MagicMock(text="2")
    li3 = MagicMock(text="3")

    pagination.find_elements.return_value = [li1, li2, li3]
    scraper.driver.find_element.return_value = pagination

    pages = scraper._get_number_of_pages()

    assert pages == 2

# Test processing current page
def test_process_current_page(scraper):
    li1 = MagicMock()
    li2 = MagicMock()

    ul = MagicMock()
    ul.find_elements.return_value = [li1, li2]

    scraper.driver.find_element.return_value = ul
    scraper._extract_listing_info = MagicMock(side_effect=[["a"], None])

    results = scraper._process_current_page()

    assert results == [["a"]]

# Test extract from a single listing element into a structured list
def test_extract_listing_info_success(scraper):
    li = MagicMock()

    desc = MagicMock(text="x\n2 pokoje\ny\n45 m2")
    price = MagicMock(text="500000")
    title = MagicMock(text="Mieszkanie")
    para = MagicMock(text="Opis")

    li.find_element.side_effect = [
        desc,
        price,
        MagicMock(get_attribute=MagicMock(return_value="http://offer")),
        title,
        para,
    ]

    result = scraper._extract_listing_info(li)

    assert result == [
        "500000",
        "2 pokoje",
        "45 m2",
        "http://offer",
        "Mieszkanie",
        "Opis",
    ]

# Test extract listing errors - return None
def test_extract_listing_info_exception(scraper):
    li = MagicMock()
    li.find_element.side_effect = Exception()

    result = scraper._extract_listing_info(li)

    assert result is None

# Tests recursive scraping logic to check accumulating results across multiple pages
@patch("scrapers.otodom_scraper.time.sleep")
def test_scrape_page_and_recurse(mock_sleep, scraper):
    scraper._process_current_page = MagicMock(
        side_effect=[[1, 2], [3]]
    )

    pagination = MagicMock()
    next_btn = MagicMock()
    pagination.find_elements.return_value = [MagicMock(), next_btn]
    scraper.driver.find_element.return_value = pagination

    result = scraper._scrape_page_and_recurse(
        current_page=1,
        pages_number=2,
        all_results=[]
    )

    assert result == [1, 2, 3]

# Test full scrape execution
@patch.object(OtodomScraper, "_get_number_of_pages", side_effect=NoSuchElementException)
@patch.object(OtodomScraper, "_process_current_page", return_value=["x"])
@patch.object(OtodomScraper, "_navigate_to_listings")
@patch.object(OtodomScraper, "_open_home_page_and_accept_cookies")
@patch.object(OtodomScraper, "init_driver")
@patch.object(OtodomScraper, "quit")
def test_scrape_single_page(
    mock_quit,
    mock_init,
    mock_open,
    mock_nav,
    mock_process,
    mock_pages,
    scraper,
):
    result = scraper.scrape()

    assert result == ["x"]
    mock_quit.assert_called_once()
