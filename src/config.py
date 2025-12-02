"""
Configuration management for the housing price prediction project
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.absolute()

# Load environment variables from .env file
load_dotenv(PROJECT_ROOT / ".env")

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Model directory
MODEL_DIR = PROJECT_ROOT / "models"

# File paths
RAW_DATA_FILE = RAW_DATA_DIR / "housing_data.csv"
PROCESSED_DATA_FILE = PROCESSED_DATA_DIR / "processed_data.csv"
MODEL_FILE = MODEL_DIR / "regression_model.pkl"

# Model configuration
FEATURE_COLUMNS = ['bedrooms', 'bathrooms', 'area', 'room_bath_ratio']
TARGET_COLUMN = 'price'
TEST_SIZE = 0.2
RANDOM_STATE = 42

# Hyperparameter tuning configuration
USE_GRID_SEARCH = True
CV_FOLDS = 5
N_JOBS = -1

# Application configuration
APP_HOST = "0.0.0.0"
APP_PORT = 7860

# AI Analysis configuration (AWS Bedrock + Claude)
AI_ENABLED = os.getenv("AI_ENABLED", "true").lower() == "true"
AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "us.anthropic.claude-sonnet-4-20250514-v1:0")

# AI Analysis options
INCLUDE_INVESTMENT_ADVICE = os.getenv("INCLUDE_INVESTMENT_ADVICE", "true").lower() == "true"

# Ensure directories exist
def ensure_directories():
    """Create necessary directories if they don't exist"""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    ensure_directories()
    print("Directories created successfully!")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Data directory: {DATA_DIR}")
    print(f"Model directory: {MODEL_DIR}")
