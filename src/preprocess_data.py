"""
Preprocess raw data and generate processed data with engineered features
"""
import logging
from utils.data_processing import preprocess_data
from config import RAW_DATA_FILE, PROCESSED_DATA_FILE, ensure_directories

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main preprocessing pipeline"""
    logger.info("="*60)
    logger.info("DATA PREPROCESSING PIPELINE")
    logger.info("="*60)
    
    # Ensure directories exist
    ensure_directories()
    
    # Load and preprocess data
    logger.info(f"Loading raw data from: {RAW_DATA_FILE}")
    
    try:
        processed_data = preprocess_data(str(RAW_DATA_FILE))
        
        # Save processed data
        processed_data.to_csv(PROCESSED_DATA_FILE, index=False)
        logger.info(f"\nProcessed data saved to: {PROCESSED_DATA_FILE}")
        logger.info(f"Total samples: {len(processed_data)}")
        logger.info(f"Features: {list(processed_data.columns)}")
        
        # Display sample statistics
        logger.info("\n" + "="*60)
        logger.info("DATA STATISTICS")
        logger.info("="*60)
        logger.info(f"\n{processed_data.describe()}")
        
        logger.info("\n" + "="*60)
        logger.info("Preprocessing complete! ✓")
        logger.info("="*60)
        logger.info("\nNext step:")
        logger.info("  Run 'python src/train.py' to train the model")
        
    except FileNotFoundError:
        logger.error(f"Raw data file not found: {RAW_DATA_FILE}")
        logger.error("Please ensure the raw data file exists before preprocessing.")
        return False
    except Exception as e:
        logger.error(f"Preprocessing failed: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)