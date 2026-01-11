import unittest
import pandas as pd
from core.data_processor import DataProcessor

class TestDataProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = DataProcessor()

    def test_successful_parsing(self):
        raw_mock = [["500 000 zł", "2 pokoje", "50 m²", "url", "Title", "A, B, C"]]
        df = self.processor.parse(raw_mock)
        
        self.assertEqual(len(df), 1)
        self.assertEqual(df.columns.tolist(), ['price', 'n_rooms', 'area', 'price_per_m2', 'link', 'title', 'address', 'district'])
        self.assertEqual(df.iloc[0]['price'], 500000)
        self.assertEqual(df.iloc[0]['n_rooms'], 2)
        self.assertEqual(df.iloc[0]['area'], 50.0)
        self.assertEqual(df.iloc[0]['price_per_m2'], 10000.0)
        self.assertEqual(df.iloc[0]['link'], "url")
        self.assertEqual(df.iloc[0]['title'], "Title")
        self.assertEqual(df.iloc[0]['address'], "A, B, C")
        self.assertEqual(df.iloc[0]['district'], "A")

    def test_invalid_data_handling(self):
        raw_mock = [["Price on request", "None", "0 m²", "url", "Title", "Addr"]]
        df = self.processor.parse(raw_mock)
        # Should skip the row instead of crashing
        self.assertEqual(len(df), 0)

if __name__ == "__main__":
    unittest.main()