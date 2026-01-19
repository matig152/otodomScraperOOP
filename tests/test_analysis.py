import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
import sys

# Mock for Streamlit
mock_st = MagicMock()
mock_st.cache_data = lambda f: f
mock_st.sidebar = MagicMock()
sys.modules["streamlit"] = mock_st

from analysis import PropertyDashboard

@pytest.fixture
def dashboard():
    mock_st.reset_mock()
    mock_st.columns.side_effect = lambda n: [MagicMock() for _ in range(n)]
    mock_st.tabs.return_value = [MagicMock() for _ in range(2)]
    return PropertyDashboard()

# Test getting available dates
@patch("analysis.os.listdir")
@patch("analysis.os.path.isdir")
def test_get_available_dates(mock_isdir, mock_listdir, dashboard):
    mock_listdir.return_value = ["scrape-res-2024-01-01", "scrape-res-2024-01-02"]
    mock_isdir.return_value = True
    dates = dashboard.get_available_dates()
    assert dates == ["2024-01-02", "2024-01-01"]

# Test loading data properly while file exists
@patch("analysis.os.path.exists", return_value=True)
@patch("analysis.pd.read_csv")
def test_load_data_file_exists(mock_read, mock_exists, dashboard):
    df = pd.DataFrame({"price": [100]})
    mock_read.return_value = df
    result = dashboard.load_data("2024-01-01", "Ciechocinek", "Na sprzedaż")
    assert not result.empty

# Test loading data properly (empty) while file not exists
@patch("analysis.os.path.exists", return_value=False)
def test_load_data_file_missing(mock_exists, dashboard):
    df = dashboard.load_data("2024-01-01", "Ciechocinek", "Na sprzedaż")
    assert df.empty

# Test rendering sidebar and mapping names
@patch("analysis.os.listdir")
@patch("analysis.os.path.exists", return_value=True)
def test_render_sidebar(mock_exists, mock_listdir, dashboard):
    dashboard.get_available_dates = MagicMock(return_value=["2024-01-01"])
    mock_st.sidebar.selectbox.side_effect = ["2024-01-01", "Ciechocinek", "Cena"]
    mock_listdir.return_value = ["data_Ciechocinek_Na_sprzedaż.csv"]
    
    date, city, var = dashboard.render_sidebar()
    assert date == "2024-01-01"
    assert city == "Ciechocinek"
    assert var == "price"

# Test rendering metrics
def test_render_metrics(dashboard):
    df_sell = pd.DataFrame({"price": [500000]})
    df_rent = pd.DataFrame({"price": [2000]})
    dashboard.render_metrics(df_rent, df_sell, "price")
    assert mock_st.metric.call_count == 3

# Test rendering plots
@patch("analysis.px.histogram")
@patch("analysis.px.box")
@patch("analysis.plt.subplots")
def test_render_plots(mock_subs, mock_box, mock_hist, dashboard):
    mock_subs.return_value = (MagicMock(), MagicMock())
    df = pd.DataFrame({"price": [1, 2, 3]})
    time_df = pd.DataFrame({"means": [10, 20]}, index=["2024-01-01", "2024-01-02"])
    
    dashboard.render_plots(df, "price", time_df)
    
    mock_hist.assert_called_once()
    mock_box.assert_called_once()

# Test rendering all objects and running
@patch.object(PropertyDashboard, "get_available_dates", return_value=["2024-01-01"])
@patch.object(PropertyDashboard, "render_sidebar", return_value=("2024-01-01", "Ciechocinek", "price"))
@patch.object(PropertyDashboard, "render_metrics")
@patch.object(PropertyDashboard, "render_plots")
@patch.object(PropertyDashboard, "load_data")
@patch("analysis.pd.read_csv") # Mockujemy pd.read_csv dla pętli obliczającej średnie
def test_run_success(mock_read_loop, mock_load, mock_plots, mock_metrics, mock_sidebar, mock_dates, dashboard):
    df = pd.DataFrame({"price": [100]})
    mock_load.return_value = df
    mock_read_loop.return_value = df # Zwracamy df dla pętli wewnątrz metody run()
    
    dashboard.run()
    
    assert mock_plots.call_count == 2
    mock_metrics.assert_called_once()