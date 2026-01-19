import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import os
from core.data_processor import DataProcessor
from pathlib import Path

class PropertyDashboard:
    def __init__(self):
        st.set_page_config(page_title="Real Estate Analyzer", layout="wide")
        self.data_dir = Path.cwd() / "scrape_results"
        self.variables = {
            'Cena': 'price',
            'Powierzchnia': 'area',
            'Cena za m²': 'price_per_m2',
            'Liczba pokoi': 'n_rooms'
        }

    def get_available_dates(self):
        dirs = [
            d for d in os.listdir(self.data_dir) 
            if os.path.isdir(os.path.join(self.data_dir, d)) and d.startswith("scrape-res-")
        ]
        return sorted([d.replace("scrape-res-", "") for d in dirs if d.startswith("scrape-res-")], reverse=True)

    @st.cache_data
    def load_data(_self, date, city, offer_type):
        """Standard method to load data safely."""
        path = f"scrape_results/scrape-res-{date}/data_{city}_{offer_type.replace(' ', '_')}.csv"
        if os.path.exists(path):
            return pd.read_csv(path)
        return pd.DataFrame()

    def render_sidebar(self):
        st.sidebar.header("Ustawienia Filtrowania")
        
        dates = self.get_available_dates()
        selected_date = st.sidebar.selectbox("Data skanowania:", dates)
        
        # Logic to find cities in that date folder
        folder_path = f"scrape_results/scrape-res-{selected_date}"
        files = os.listdir(folder_path) if os.path.exists(folder_path) else []
        cities = list(set([f.split('_')[1] for f in files if f.startswith("data_")]))
        selected_city = st.sidebar.selectbox("Miasto:", cities)
        
        var_label = st.sidebar.selectbox("Zmienna do analizy:", list(self.variables.keys()))
        return selected_date, selected_city, self.variables[var_label]

    def render_metrics(self, df_rent, df_sell, col_name):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Ofert Sprzedaży", len(df_sell))
        with col2:
            st.metric("Ofert Wynajmu", len(df_rent))
        with col3:
            if not df_rent.empty and not df_sell.empty:
                roi = ((12 * df_rent['price'].mean()) / df_sell['price'].mean()) * 100
                st.metric("Średnie ROI", f"{roi:.2f}%")

    def render_plots(self, df, var_col, time_df):

        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.histogram(df, x=var_col, nbins=30, title=f"Rozkład zmiennej: {var_col}",
                           color_discrete_sequence=['#3366ff'])
            st.plotly_chart(fig, use_container_width=True)
            fig = px.box(df, x=var_col, color_discrete_sequence=['#3366ff'])
            st.plotly_chart(fig)
        with col2:
            st.subheader("Zmiany wartości w czasie")
            fig, ax = plt.subplots(figsize=(7,3))
            sns.lineplot(x = time_df.index, y = time_df["means"], data = time_df)
            ax.set_ylabel(f"{var_col}")
            st.pyplot(fig)
            

    def run(self):
        st.header("🏢 Analiza Nieruchomości")
        date, city, var_col = self.render_sidebar()
        dates = self.get_available_dates()
        
        df_sell = self.load_data(date, city, "Na sprzedaż")
        df_rent = self.load_data(date, city, "Na wynajem")
        
        if df_sell.empty or df_rent.empty:
            st.warning("Brak danych dla wybranego zakresu.")
            return
        
        means = []
        for date in dates:
            data = pd.read_csv(f"scrape_results/scrape-res-{date}/data_{city}_Na_sprzedaż.csv")
            means.append(data[var_col].mean())

        time_df_sell = pd.DataFrame({'dates': dates, 'means': means})
        time_df_sell = time_df_sell.set_index('dates')
        
        means = []
        for date in dates:
            data = pd.read_csv(f"scrape_results/scrape-res-{date}/data_{city}_Na_wynajem.csv")
            means.append(data[var_col].mean())

        time_df_rent = pd.DataFrame({'dates': dates, 'means': means})
        time_df_rent = time_df_rent.set_index('dates')

        self.render_metrics(df_rent, df_sell, var_col)
        
        tab1, tab2 = st.tabs(["Sprzedaż", "Wynajem"])
        with tab1:
            self.render_plots(df_sell, var_col, time_df_sell)
        with tab2:
            self.render_plots(df_rent, var_col, time_df_rent)

if __name__ == "__main__":
    app = PropertyDashboard()
    app.run()