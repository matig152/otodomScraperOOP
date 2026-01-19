import unittest
from unittest.mock import MagicMock, patch
from core.utils import SeleniumHelper

class TestSeleniumHelper(unittest.TestCase):
    
    # Test safe_click
    @patch('core.utils.WebDriverWait')
    def test_safe_click(self, mock_wait):
        mock_driver = MagicMock()
        mock_element = MagicMock()
        
        mock_wait.return_value.until.return_value = mock_element
        
        SeleniumHelper.safe_click(mock_driver, "//button[@id='test']")
        
        mock_element.click.assert_called_once()

    # Test safe_send_keys
    @patch('core.utils.WebDriverWait')
    def test_safe_send_keys(self, mock_wait):
        mock_driver = MagicMock()
        mock_element = MagicMock()
        mock_wait.return_value.until.return_value = mock_element
        
        SeleniumHelper.safe_send_keys(mock_driver, "//input", "Warszawa")
        
        mock_element.clear.assert_called_once()
        mock_element.send_keys.assert_called_with("Warszawa")