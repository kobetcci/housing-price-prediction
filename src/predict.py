import pandas as pd
import joblib
import os
import logging
from typing import Dict, Union
from utils.data_processing import preprocess_input

logger = logging.getLogger(__name__)

def validate_features(features: Dict[str, float]) -> None:
    """Validate input features
    
    Args:
        features: Dictionary of input features
        
    Raises:
        ValueError: If features are out of valid range
    """
    if 'bedrooms' in features:
        if not 0 < features['bedrooms'] <= 10:
            raise ValueError("Bedrooms must be between 1 and 10")
    if 'bathrooms' in features:
        if not 0 < features['bathrooms'] <= 10:
            raise ValueError("Bathrooms must be between 1 and 10")
    if 'area' in features:
        if not 100 <= features['area'] <= 5000:
            raise ValueError("Area must be between 100 and 5000 sq ft")

def predict_single(model_path: str, features: Union[Dict[str, float], list]) -> float:
    """Make a single prediction using the trained model with validation
    
    Args:
        model_path: Path to the trained model file
        features: Dictionary or list of input features
        
    Returns:
        Predicted price as float
        
    Raises:
        Exception: If prediction fails
    """
    try:
        # Load the trained model data
        model_data = joblib.load(model_path)
        
        # Check if it's the new format (dict) or old format (just model)
        if isinstance(model_data, dict):
            model = model_data['model']
            scaler = model_data['scaler']
            feature_names = model_data.get('feature_names', ['bedrooms', 'bathrooms', 'area'])
        else:
            # Old format - just the model
            model = model_data
            scaler = None
            feature_names = ['bedrooms', 'bathrooms', 'area']
            logger.warning("Old model format detected. Please retrain for better performance.")
        
        # Validate basic input
        if isinstance(features, dict):
            validate_features(features)
            # Add engineered features
            features = preprocess_input(features)
        
        # Convert features to DataFrame
        if isinstance(features, dict):
            df = pd.DataFrame([features])[feature_names]
        else:
            df = pd.DataFrame([features], columns=feature_names)
        
        # Apply scaling if scaler exists
        if scaler is not None:
            df_scaled = scaler.transform(df)
        else:
            df_scaled = df
        
        # Make prediction
        prediction = model.predict(df_scaled)
        
        logger.info(f"Prediction made: {prediction[0]:,.2f} NTD")
        return float(prediction[0])
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise Exception(f"Prediction error: {str(e)}")

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    model_path = os.path.join(os.path.dirname(__file__), '../models/regression_model.pkl')
    
    # Example prediction
    sample_features = {'bedrooms': 3, 'bathrooms': 2, 'area': 1000}
    try:
        price = predict_single(model_path, sample_features)
        print(f"Predicted price: NT$ {price:,.2f}")
    except Exception as e:
        print(f"Error: {str(e)}")