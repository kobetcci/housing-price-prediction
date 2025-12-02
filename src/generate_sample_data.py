"""
Generate sample housing data for training and testing
"""
import pandas as pd
import numpy as np
from config import RAW_DATA_FILE, ensure_directories

def generate_sample_data(n_samples=1000, seed=42):
    """
    Generate synthetic housing data for New Taipei City
    
    Parameters:
    - n_samples: Number of samples to generate
    - seed: Random seed for reproducibility
    """
    np.random.seed(seed)
    
    # Generate features
    bedrooms = np.random.randint(1, 6, size=n_samples)
    bathrooms = np.random.randint(1, 4, size=n_samples)
    area = np.random.randint(400, 2500, size=n_samples)
    
    # Generate price based on a realistic formula with some noise
    # Base price formula: price = 10000 * area + 500000 * bedrooms + 300000 * bathrooms + noise
    base_price = (10000 * area + 
                  500000 * bedrooms + 
                  300000 * bathrooms)
    
    # Add some noise (±20% variation)
    noise = np.random.normal(0, base_price * 0.1, size=n_samples)
    price = base_price + noise
    
    # Ensure prices are positive and realistic
    price = np.maximum(price, 1000000)  # Minimum 1M NTD
    
    # Create DataFrame
    data = pd.DataFrame({
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'area': area,
        'price': price.astype(int)
    })
    
    return data

def save_sample_data():
    """Generate and save sample data"""
    ensure_directories()
    
    print("Generating sample housing data...")
    data = generate_sample_data(n_samples=1000)
    
    # Save to CSV
    data.to_csv(RAW_DATA_FILE, index=False)
    print(f"Sample data saved to: {RAW_DATA_FILE}")
    print(f"Generated {len(data)} samples")
    print("\nData statistics:")
    print(data.describe())
    print("\nFirst 5 rows:")
    print(data.head())
    
    return data

if __name__ == "__main__":
    save_sample_data()
