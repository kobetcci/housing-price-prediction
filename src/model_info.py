"""
Display model information and metadata
"""
import joblib
import os
from pathlib import Path

def get_model_info(model_path=None):
    """
    Get information about the trained model
    
    Returns:
    - Dictionary with model metadata
    """
    if model_path is None:
        model_path = Path(__file__).parent.parent / "models" / "regression_model.pkl"
    
    try:
        model_data = joblib.load(model_path)
        
        if isinstance(model_data, dict):
            # New format
            info = {
                'model_name': model_data.get('model_name', 'Unknown'),
                'feature_names': model_data.get('feature_names', []),
                'metrics': model_data.get('metrics', {}),
                'has_scaler': model_data.get('scaler') is not None,
                'format': 'New (with scaler)'
            }
        else:
            # Old format
            info = {
                'model_name': 'Legacy Model',
                'feature_names': ['bedrooms', 'bathrooms', 'area'],
                'metrics': {},
                'has_scaler': False,
                'format': 'Old (no scaler)'
            }
        
        return info
    
    except FileNotFoundError:
        return {
            'error': 'Model file not found',
            'path': str(model_path)
        }
    except Exception as e:
        return {
            'error': str(e)
        }

def print_model_info(model_path=None):
    """Print formatted model information"""
    info = get_model_info(model_path)
    
    if 'error' in info:
        print(f"Error: {info['error']}")
        if 'path' in info:
            print(f"Path: {info['path']}")
        return
    
    print("\n" + "="*60)
    print("MODEL INFORMATION")
    print("="*60)
    print(f"Model Name:        {info['model_name']}")
    print(f"Model Format:      {info['format']}")
    print(f"Has Scaler:        {'Yes' if info['has_scaler'] else 'No'}")
    print(f"Features:          {', '.join(info['feature_names'])}")
    
    if info['metrics']:
        print("\n" + "-"*60)
        print("PERFORMANCE METRICS")
        print("-"*60)
        metrics = info['metrics']
        print(f"CV R² Score:       {metrics.get('cv_mean', 0):.4f} (+/- {metrics.get('cv_std', 0):.4f})")
        print(f"Train R² Score:    {metrics.get('train_r2', 0):.4f}")
        print(f"Test R² Score:     {metrics.get('test_r2', 0):.4f}")
        print(f"Train RMSE:        NT$ {metrics.get('train_rmse', 0):,.2f}")
        print(f"Test RMSE:         NT$ {metrics.get('test_rmse', 0):,.2f}")
        print(f"Test MAE:          NT$ {metrics.get('test_mae', 0):,.2f}")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    print_model_info()
