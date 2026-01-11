import yaml
import os
from datetime import datetime
from scrapers.otodom_scraper import OtodomScraper
from core.data_processor import DataProcessor

def run_pipeline():
    with open('locators.yml', 'r', encoding='utf-8') as f:
        loc = yaml.safe_load(f)

    today = datetime.today().strftime('%Y-%m-%d')
    processor = DataProcessor()

    cities = ["Ciechocinek"]
    for city in cities:
        scraper = OtodomScraper(city, "Na sprzedaż", loc, headless=False)
        # 1. Scrape
        raw_data = scraper.scrape()
        
        # 2. Process
        clean_df = processor.parse(raw_data)
        
        # 3. Save
        path = f"scrape_results/scrape-res-{today}"
        os.makedirs(path, exist_ok=True)
        clean_df.to_csv(f"{path}/data_{city}_Na_sprzedaż.csv", index=False)
        print(f"Done: {city}")

if __name__ == "__main__":
    run_pipeline()