"""
Train the housing price prediction model with hyperparameter tuning
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, learning_curve
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import matplotlib.pyplot as plt
import logging
from typing import Tuple, Dict, Any
from config import (PROCESSED_DATA_FILE, MODEL_FILE, FEATURE_COLUMNS,
                   TARGET_COLUMN, TEST_SIZE, RANDOM_STATE, ensure_directories,
                   USE_GRID_SEARCH, CV_FOLDS, N_JOBS, MODEL_DIR)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def plot_learning_curve(model, X, y, model_name: str, save_path=None):
    """Plot learning curve to diagnose bias/variance"""
    train_sizes, train_scores, val_scores = learning_curve(
        model, X, y, cv=5, n_jobs=-1,
        train_sizes=np.linspace(0.1, 1.0, 10),
        scoring='r2'
    )
    
    train_mean = np.mean(train_scores, axis=1)
    train_std = np.std(train_scores, axis=1)
    val_mean = np.mean(val_scores, axis=1)
    val_std = np.std(val_scores, axis=1)
    
    plt.figure(figsize=(10, 6))
    plt.plot(train_sizes, train_mean, label='Training score', color='blue', marker='o')
    plt.fill_between(train_sizes, train_mean - train_std, train_mean + train_std, alpha=0.15, color='blue')
    plt.plot(train_sizes, val_mean, label='Cross-validation score', color='red', marker='s')
    plt.fill_between(train_sizes, val_mean - val_std, val_mean + val_std, alpha=0.15, color='red')
    
    plt.xlabel('Training Set Size')
    plt.ylabel('R² Score')
    plt.title(f'Learning Curve - {model_name}')
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Learning curve saved to: {save_path}")
    plt.close()

def plot_feature_importance(model, feature_names: list, model_name: str, save_path=None):
    """Plot feature importance for tree-based models"""
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        indices = np.argsort(importances)[::-1]
        
        plt.figure(figsize=(10, 6))
        plt.title(f'Feature Importance - {model_name}')
        plt.bar(range(len(importances)), importances[indices])
        plt.xticks(range(len(importances)), [feature_names[i] for i in indices], rotation=45, ha='right')
        plt.xlabel('Features')
        plt.ylabel('Importance')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Feature importance plot saved to: {save_path}")
        plt.close()
        
        # Log feature importance
        logger.info("\nFeature Importance:")
        for i in indices:
            logger.info(f"  {feature_names[i]}: {importances[i]:.4f}")

def get_hyperparameter_grid(model_name: str) -> Dict[str, list]:
    """Get hyperparameter grid for each model"""
    if model_name == 'Random Forest':
        return {
            'n_estimators': [100, 200, 300],
            'max_depth': [10, 15, 20, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }
    elif model_name == 'Gradient Boosting':
        return {
            'n_estimators': [100, 200, 300],
            'max_depth': [3, 5, 7],
            'learning_rate': [0.01, 0.05, 0.1],
            'min_samples_split': [2, 5, 10]
        }
    else:
        return {}

def train_model(verbose: bool = True, compare_models: bool = True, use_grid_search: bool = USE_GRID_SEARCH) -> Tuple[Any, StandardScaler, Dict]:
    """
    Train the regression model with multiple algorithms, feature scaling, and hyperparameter tuning
    
    Parameters:
    - verbose: Whether to print training information
    - compare_models: Whether to compare multiple models
    - use_grid_search: Whether to use grid search for hyperparameter tuning
    
    Returns:
    - Tuple of (best_model, scaler, results)
    """
    ensure_directories()
    
    if verbose:
        logger.info("="*60)
        logger.info("HOUSING PRICE PREDICTION - MODEL TRAINING")
        logger.info("="*60)
    
    # Load the processed data
    if verbose:
        logger.info(f"Loading data from: {PROCESSED_DATA_FILE}")
    
    try:
        data = pd.read_csv(PROCESSED_DATA_FILE)
    except FileNotFoundError:
        logger.error(f"Data file not found at {PROCESSED_DATA_FILE}")
        logger.error("Please run generate_sample_data.py first.")
        return None
    
    if verbose:
        logger.info(f"Loaded {len(data)} samples")
        logger.info(f"Features: {FEATURE_COLUMNS}")
        logger.info(f"Target: {TARGET_COLUMN}")
    
    # Define features and target variable
    X = data[FEATURE_COLUMNS]
    y = data[TARGET_COLUMN]
    
    # Feature scaling
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Split the data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )
    
    if verbose:
        logger.info(f"Training set size: {len(X_train)}")
        logger.info(f"Test set size: {len(X_test)}")
    
    # Define models to compare
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(
            n_estimators=100, 
            max_depth=10,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        'Gradient Boosting': GradientBoostingRegressor(
            n_estimators=100,
            max_depth=5,
            random_state=RANDOM_STATE
        )
    }
    
    best_model = None
    best_score = -np.inf
    best_name = None
    results = {}
    
    if verbose:
        logger.info("\n" + "="*60)
        logger.info("COMPARING MODELS")
        logger.info("="*60)
    
    for name, model in models.items():
        if verbose:
            logger.info(f"\nTraining {name}...")
        
        # Hyperparameter tuning with Grid Search
        if use_grid_search and name in ['Random Forest', 'Gradient Boosting']:
            param_grid = get_hyperparameter_grid(name)
            if verbose:
                logger.info(f"  Performing Grid Search with {len(param_grid)} parameters...")
            
            grid_search = GridSearchCV(
                model, param_grid, cv=CV_FOLDS,
                scoring='r2', n_jobs=N_JOBS, verbose=0
            )
            grid_search.fit(X_train, y_train)
            model = grid_search.best_estimator_
            
            if verbose:
                logger.info(f"  Best parameters: {grid_search.best_params_}")
                logger.info(f"  Best CV score: {grid_search.best_score_:.4f}")
        else:
            # Cross-validation without grid search
            cv_scores = cross_val_score(
                model, X_train, y_train,
                cv=CV_FOLDS, scoring='r2', n_jobs=N_JOBS
            )
            if verbose:
                logger.info(f"  CV R² Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Train on full training set
        model.fit(X_train, y_train)
        
        # Evaluate on training set
        y_train_pred = model.predict(X_train)
        train_r2 = r2_score(y_train, y_train_pred)
        train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
        
        # Evaluate on test set
        y_test_pred = model.predict(X_test)
        test_r2 = r2_score(y_test, y_test_pred)
        test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
        test_mae = mean_absolute_error(y_test, y_test_pred)
        
        results[name] = {
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'train_r2': train_r2,
            'train_rmse': train_rmse,
            'test_r2': test_r2,
            'test_rmse': test_rmse,
            'test_mae': test_mae
        }
        
        if verbose:
            logger.info(f"  CV R² Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
            logger.info(f"  Train R² Score: {train_r2:.4f}")
            logger.info(f"  Test R² Score: {test_r2:.4f}")
            logger.info(f"  Test RMSE: {test_rmse:,.2f} NTD")
            logger.info(f"  Test MAE: {test_mae:,.2f} NTD")
        
        # Track best model
        if test_r2 > best_score:
            best_score = test_r2
            best_model = model
            best_name = name
    
    if verbose:
        logger.info("\n" + "="*60)
        logger.info(f"BEST MODEL: {best_name}")
        logger.info("="*60)
        logger.info(f"Test R² Score: {results[best_name]['test_r2']:.4f}")
        logger.info(f"Test RMSE: {results[best_name]['test_rmse']:,.2f} NTD")
        logger.info(f"Test MAE: {results[best_name]['test_mae']:,.2f} NTD")
    
    # Generate visualizations
    if verbose:
        logger.info("\nGenerating visualizations...")
        
        # Feature importance
        plot_feature_importance(
            best_model, FEATURE_COLUMNS, best_name,
            save_path=MODEL_DIR / f"{best_name.lower().replace(' ', '_')}_feature_importance.png"
        )
        
        # Learning curve
        plot_learning_curve(
            best_model, X_train, y_train, best_name,
            save_path=MODEL_DIR / f"{best_name.lower().replace(' ', '_')}_learning_curve.png"
        )
    
    # Save the best model with scaler
    model_data = {
        'model': best_model,
        'scaler': scaler,
        'feature_names': FEATURE_COLUMNS,
        'model_name': best_name,
        'metrics': results[best_name]
    }
    joblib.dump(model_data, MODEL_FILE)
    
    if verbose:
        logger.info(f"\nModel and scaler saved to: {MODEL_FILE}")
        logger.info("\n" + "="*60)
        logger.info("TRAINING SUMMARY")
        logger.info("="*60)
        logger.info(f"✓ Best Model: {best_name}")
        logger.info(f"✓ Features: {', '.join(FEATURE_COLUMNS)}")
        logger.info(f"✓ Training Samples: {len(X_train)}")
        logger.info(f"✓ Test Samples: {len(X_test)}")
        logger.info(f"✓ Test R² Score: {results[best_name]['test_r2']:.4f}")
        logger.info(f"✓ Test RMSE: {results[best_name]['test_rmse']:,.2f} NTD")
        logger.info(f"✓ Test MAE: {results[best_name]['test_mae']:,.2f} NTD")
        logger.info("="*60)
        logger.info("\nTraining complete! ✓")
        logger.info("\nGenerated files:")
        logger.info(f"  - Model: {MODEL_FILE}")
        logger.info(f"  - Feature importance plot")
        logger.info(f"  - Learning curve plot")
        logger.info("\nNext steps:")
        logger.info("  1. Run 'python src/evaluate.py' to see detailed evaluation")
        logger.info("  2. Run 'python src/app.py' to start the web interface")
    
    return best_model, scaler, results

if __name__ == "__main__":
    train_model(verbose=True, compare_models=True)