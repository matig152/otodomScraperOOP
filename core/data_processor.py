import pandas as pd

class DataProcessor:
    def __init__(self):
        self.columns = ['price', 'n_rooms', 'area', 'price_per_m2', 'link', 'title', 'address', 'district']

    def parse(self, raw_data_list):
        """Converts raw list of lists into a cleaned DataFrame."""
        if not raw_data_list:
            return pd.DataFrame(columns=self.columns)

        cleaned_rows = []
        for row in raw_data_list:
            try:
                # 1. Price
                price_val = row[0].replace(' ', '').replace('zł', '')
                if not price_val.isdigit(): continue
                price = int(price_val)

                # 2. Rooms
                rooms_text = row[1]
                n_rooms = int(rooms_text.split(' ')[0]) if 'poko' in rooms_text else 0

                # 3. Area
                area_text = row[2].replace(' m²', '').replace(',', '.')
                area = float(area_text)

                # 4. District
                address_text = row[5]
                parts = address_text.split(',')
                district = parts[-3].strip() if len(parts) >= 3 else "Unknown"

                cleaned_rows.append({
                    'price': price, 'n_rooms': n_rooms, 'area': area,
                    'price_per_m2': round(price / area, 2),
                    'link': row[3], 'title': row[4], 'address': address_text, 'district': district
                })
            except (IndexError, ValueError):
                continue

        return pd.DataFrame(cleaned_rows)