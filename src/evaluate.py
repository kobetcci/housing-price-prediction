"""
Model evaluation utilities
"""
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from config import MODEL_FILE, PROCESSED_DATA_FILE, MODEL_DIR

def load_model_and_data():
    """Load trained model and test data"""
    model_data = joblib.load(MODEL_FILE)
    
    # Check if it's the new format (dict) or old format (just model)
    if isinstance(model_data, dict):
        model = model_data['model']
        scaler = model_data['scaler']
    else:
        # Old format - just the model
        model = model_data
        scaler = None
        print("Warning: Old model format detected. Evaluation may not be accurate.")
    
    data = pd.read_csv(PROCESSED_DATA_FILE)
    return model, scaler, data

def evaluate_model(model, X_test, y_test, scaler=None):
    """
    Evaluate model performance
    
    Returns:
    - Dictionary with evaluation metrics
    """
    # Apply scaling if scaler exists
    if scaler is not None:
        X_test_scaled = scaler.transform(X_test)
    else:
        X_test_scaled = X_test
    
    y_pred = model.predict(X_test_scaled)
    
    metrics = {
        'R2 Score': r2_score(y_test, y_pred),
        'RMSE': np.sqrt(mean_squared_error(y_test, y_pred)),
        'MAE': mean_absolute_error(y_test, y_pred),
        'MAPE': np.mean(np.abs((y_test - y_pred) / y_test)) * 100
    }
    
    return metrics, y_pred

def plot_predictions(y_test, y_pred, save_path=None):
    """Plot actual vs predicted values"""
    plt.figure(figsize=(10, 6))
    plt.scatter(y_test, y_pred, alpha=0.5)
    plt.plot([y_test.min(), y_test.max()], 
             [y_test.min(), y_test.max()], 
             'r--', lw=2, label='Perfect Prediction')
    plt.xlabel('Actual Price (NTD)')
    plt.ylabel('Predicted Price (NTD)')
    plt.title('Actual vs Predicted Housing Prices')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to: {save_path}")
    else:
        plt.show()
    plt.close()

def plot_residuals(y_test, y_pred, save_path=None):
    """Plot residuals distribution"""
    residuals = y_test - y_pred
    
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    
    # Residuals scatter plot
    axes[0].scatter(y_pred, residuals, alpha=0.5)
    axes[0].axhline(y=0, color='r', linestyle='--')
    axes[0].set_xlabel('Predicted Price (NTD)')
    axes[0].set_ylabel('Residuals')
    axes[0].set_title('Residual Plot')
    axes[0].grid(True, alpha=0.3)
    
    # Residuals distribution
    axes[1].hist(residuals, bins=30, edgecolor='black')
    axes[1].set_xlabel('Residuals')
    axes[1].set_ylabel('Frequency')
    axes[1].set_title('Residuals Distribution')
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Residuals plot saved to: {save_path}")
    else:
        plt.show()
    plt.close()

def print_evaluation_report(metrics):
    """Print formatted evaluation metrics"""
    print("\n" + "="*50)
    print("MODEL EVALUATION REPORT")
    print("="*50)
    for metric, value in metrics.items():
        if metric == 'MAPE':
            print(f"{metric:20s}: {value:>12.2f}%")
        elif metric == 'R2 Score':
            print(f"{metric:20s}: {value:>12.4f}")
        else:
            print(f"{metric:20s}: {value:>12,.2f} NTD")
    print("="*50 + "\n")

if __name__ == "__main__":
    from sklearn.model_selection import train_test_split
    from config import FEATURE_COLUMNS, TARGET_COLUMN, TEST_SIZE, RANDOM_STATE
    
    print("Loading model and data...")
    model, scaler, data = load_model_and_data()
    
    X = data[FEATURE_COLUMNS]
    y = data[TARGET_COLUMN]
    
    # Split data (same split as training)
    _, X_test, _, y_test = train_test_split(X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    
    print("Evaluating model...")
    metrics, y_pred = evaluate_model(model, X_test, y_test, scaler)
    
    # Print metrics
    print_evaluation_report(metrics)
    
    # Generate plots
    plot_predictions(y_test, y_pred, MODEL_DIR / "predictions_plot.png")
    plot_residuals(y_test, y_pred, MODEL_DIR / "residuals_plot.png")
    
    print("Evaluation complete!")
