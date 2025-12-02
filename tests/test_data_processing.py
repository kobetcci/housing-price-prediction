"""
Unit tests for data processing utilities
"""
import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils.data_processing import clean_data, feature_engineering


class TestCleanData:
    """Test data cleaning functions"""
    
    def test_remove_duplicates(self):
        """Test duplicate removal"""
        data = pd.DataFrame({
            'bedrooms': [3, 3, 4],
            'bathrooms': [2, 2, 3],
            'area': [1000, 1000, 1500],
            'price': [5000000, 5000000, 7000000]
        })
        cleaned = clean_data(data)
        assert len(cleaned) == 2  # One duplicate removed
    
    def test_remove_missing_values(self):
        """Test missing value removal"""
        data = pd.DataFrame({
            'bedrooms': [3, np.nan, 4],
            'bathrooms': [2, 2, 3],
            'area': [1000, 1500, 1500],
            'price': [5000000, 7000000, 7000000]
        })
        cleaned = clean_data(data)
        assert len(cleaned) == 2  # One row with NaN removed
    
    def test_remove_negative_values(self):
        """Test removal of invalid negative values"""
        data = pd.DataFrame({
            'bedrooms': [3, -1, 4],
            'bathrooms': [2, 2, 3],
            'area': [1000, 1500, 1500],
            'price': [5000000, 7000000, 7000000]
        })
        cleaned = clean_data(data)
        assert len(cleaned) == 2  # Negative bedroom removed
        assert all(cleaned['bedrooms'] > 0)


class TestFeatureEngineering:
    """Test feature engineering functions"""
    
    def test_room_bath_ratio_created(self):
        """Test that room_bath_ratio feature is created"""
        data = pd.DataFrame({
            'bedrooms': [3, 4, 2],
            'bathrooms': [2, 3, 1],
            'area': [1000, 1500, 800],
            'price': [5000000, 7000000, 4000000]
        })
        engineered = feature_engineering(data)
        assert 'room_bath_ratio' in engineered.columns
    
    def test_room_bath_ratio_calculation(self):
        """Test room_bath_ratio calculation is correct"""
        data = pd.DataFrame({
            'bedrooms': [4],
            'bathrooms': [2],
            'area': [1000],
            'price': [5000000]
        })
        engineered = feature_engineering(data)
        expected_ratio = 4 / (2 + 0.1)
        assert abs(engineered['room_bath_ratio'].iloc[0] - expected_ratio) < 0.01
    
    def test_no_price_per_sqft(self):
        """Ensure price_per_sqft is NOT created (data leakage)"""
        data = pd.DataFrame({
            'bedrooms': [3],
            'bathrooms': [2],
            'area': [1000],
            'price': [5000000]
        })
        engineered = feature_engineering(data)
        assert 'price_per_sqft' not in engineered.columns


class TestDataValidation:
    """Test data validation"""
    
    def test_required_columns_exist(self):
        """Test that required columns are present"""
        data = pd.DataFrame({
            'bedrooms': [3],
            'bathrooms': [2],
            'area': [1000],
            'price': [5000000]
        })
        cleaned = clean_data(data)
        required_cols = ['bedrooms', 'bathrooms', 'area', 'price']
        for col in required_cols:
            assert col in cleaned.columns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
