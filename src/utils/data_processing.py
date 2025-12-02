import pandas as pd
import numpy as np
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def load_data(filepath: str) -> pd.DataFrame:
    """Load data from CSV file with validation
    
    Args:
        filepath: Path to the CSV file
        
    Returns:
        DataFrame containing the loaded data
    """
    try:
        data = pd.read_csv(filepath)
        logger.info(f"Loaded {len(data)} records from {filepath}")
        return data
    except FileNotFoundError:
        logger.error(f"File not found: {filepath}")
        raise
    except Exception as e:
        logger.error(f"Error loading data: {str(e)}")
        raise

def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    """Enhanced data cleaning with validation and outlier detection
    
    Args:
        data: Input DataFrame to clean
        
    Returns:
        Cleaned DataFrame
    """
    # Check required columns
    required_columns = ['bedrooms', 'bathrooms', 'area', 'price']
    missing_cols = [col for col in required_columns if col not in data.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    initial_count = len(data)
    logger.info(f"Initial data count: {initial_count}")
    
    # Remove duplicates
    data = data.drop_duplicates()
    logger.info(f"Removed {initial_count - len(data)} duplicate records")
    
    # Remove missing values only for required columns
    before_dropna = len(data)
    data = data.dropna(subset=required_columns)
    logger.info(f"Removed {before_dropna - len(data)} records with missing values in required columns")
    
    # Outlier detection using IQR method
    for col in ['bedrooms', 'bathrooms', 'area', 'price']:
        Q1 = data[col].quantile(0.25)
        Q3 = data[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 3 * IQR
        upper = Q3 + 3 * IQR
        outliers = ((data[col] < lower) | (data[col] > upper)).sum()
        data = data[(data[col] >= lower) & (data[col] <= upper)]
        if outliers > 0:
            logger.info(f"Removed {outliers} outliers from {col}")
    
    # Basic validation
    data = data[data['bedrooms'] > 0]
    data = data[data['bathrooms'] > 0]
    data = data[data['area'] > 0]
    data = data[data['price'] > 0]
    
    logger.info(f"Final data count after cleaning: {len(data)}")
    return data

def feature_engineering(data: pd.DataFrame, include_target: bool = True) -> pd.DataFrame:
    """Feature engineering - add derived features
    
    Args:
        data: Input DataFrame
        include_target: Whether the target column (price) is included
        
    Returns:
        DataFrame with engineered features
    """
    data = data.copy()
    
    # NOTE: price_per_sqft removed - it's a data leakage feature
    # (calculated from target variable, not available during prediction)
    
    # Rooms per bathroom ratio
    if 'bedrooms' in data.columns and 'bathrooms' in data.columns:
        data['room_bath_ratio'] = data['bedrooms'] / (data['bathrooms'] + 0.1)
        logger.info("Added feature: room_bath_ratio")
    
    logger.info(f"Feature engineering completed. Columns: {list(data.columns)}")
    return data

def preprocess_data(filepath: str) -> pd.DataFrame:
    """Complete preprocessing pipeline
    
    Args:
        filepath: Path to the raw data file
        
    Returns:
        Preprocessed DataFrame ready for training
    """
    data = load_data(filepath)
    data = clean_data(data)
    data = feature_engineering(data, include_target=True)
    return data

def preprocess_input(features: dict) -> dict:
    """Preprocess input features for prediction
    
    Args:
        features: Dictionary of input features
        
    Returns:
        Dictionary with engineered features added
    """
    if isinstance(features, dict):
        # Add engineered features
        if 'bedrooms' in features and 'bathrooms' in features:
            features['room_bath_ratio'] = features['bedrooms'] / (features['bathrooms'] + 0.1)
        
        # NOTE: price_per_sqft removed - it was causing data leakage
        
    return features