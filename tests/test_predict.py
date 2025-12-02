"""
Unit tests for prediction functionality
"""
import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from predict import validate_features


class TestValidateFeatures:
    """Test input validation for predictions"""
    
    def test_valid_bedrooms(self):
        """Test valid bedroom count"""
        features = {'bedrooms': 3, 'bathrooms': 2, 'area': 1000}
        # Should not raise exception
        validate_features(features)
    
    def test_invalid_bedrooms_zero(self):
        """Test invalid bedroom count (0)"""
        features = {'bedrooms': 0, 'bathrooms': 2, 'area': 1000}
        with pytest.raises(ValueError, match="Bedrooms must be between 1 and 10"):
            validate_features(features)
    
    def test_invalid_bedrooms_too_high(self):
        """Test invalid bedroom count (>10)"""
        features = {'bedrooms': 11, 'bathrooms': 2, 'area': 1000}
        with pytest.raises(ValueError, match="Bedrooms must be between 1 and 10"):
            validate_features(features)
    
    def test_valid_bathrooms(self):
        """Test valid bathroom count"""
        features = {'bedrooms': 3, 'bathrooms': 2, 'area': 1000}
        validate_features(features)
    
    def test_invalid_bathrooms_zero(self):
        """Test invalid bathroom count (0)"""
        features = {'bedrooms': 3, 'bathrooms': 0, 'area': 1000}
        with pytest.raises(ValueError, match="Bathrooms must be between 1 and 10"):
            validate_features(features)
    
    def test_invalid_bathrooms_too_high(self):
        """Test invalid bathroom count (>10)"""
        features = {'bedrooms': 3, 'bathrooms': 11, 'area': 1000}
        with pytest.raises(ValueError, match="Bathrooms must be between 1 and 10"):
            validate_features(features)
    
    def test_valid_area(self):
        """Test valid area"""
        features = {'bedrooms': 3, 'bathrooms': 2, 'area': 1000}
        validate_features(features)
    
    def test_invalid_area_too_small(self):
        """Test invalid area (<100)"""
        features = {'bedrooms': 3, 'bathrooms': 2, 'area': 50}
        with pytest.raises(ValueError, match="Area must be between 100 and 5000"):
            validate_features(features)
    
    def test_invalid_area_too_large(self):
        """Test invalid area (>5000)"""
        features = {'bedrooms': 3, 'bathrooms': 2, 'area': 6000}
        with pytest.raises(ValueError, match="Area must be between 100 and 5000"):
            validate_features(features)


class TestPredictionRange:
    """Test that predictions are in reasonable range"""
    
    def test_prediction_positive(self):
        """Predictions should always be positive"""
        # This would require loading actual model, so mock for now
        pass
    
    def test_prediction_reasonable_range(self):
        """Predictions should be in reasonable price range (1M - 100M NTD)"""
        # Mock test - implement when model loading in tests is set up
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
