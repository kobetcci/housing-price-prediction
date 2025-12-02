"""
FastAPI REST API for housing price prediction
Provides programmatic access to the model
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
import pandas as pd
import joblib
import os
from pathlib import Path
import logging
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Housing Price Prediction API",
    description="Predict housing prices in New Taipei City, Taiwan",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model
model_path = Path(__file__).parent.parent / "models" / "regression_model.pkl"
try:
    model_data = joblib.load(model_path)
    if isinstance(model_data, dict):
        model = model_data['model']
        scaler = model_data['scaler']
        feature_names = model_data.get('feature_names', ['bedrooms', 'bathrooms', 'area', 'room_bath_ratio'])
        model_name = model_data.get('model_name', 'Unknown')
        metrics = model_data.get('metrics', {})
        logger.info(f"✓ Model loaded: {model_name}")
    else:
        raise ValueError("Old model format not supported in API")
except Exception as e:
    logger.error(f"Failed to load model: {e}")
    model = None


# Pydantic models for request/response
class PredictionRequest(BaseModel):
    model_config = {
        "json_schema_extra": {
            "example": {
                "bedrooms": 3,
                "bathrooms": 2,
                "area": 1000
            }
        }
    }
    
    bedrooms: int = Field(..., ge=1, le=10, description="Number of bedrooms (1-10)")
    bathrooms: int = Field(..., ge=1, le=10, description="Number of bathrooms (1-10)")
    area: float = Field(..., ge=100, le=5000, description="Area in square feet (100-5000)")
    
    @validator('bedrooms', 'bathrooms')
    def check_positive(cls, v):
        if v <= 0:
            raise ValueError('Must be positive')
        return v


class PredictionResponse(BaseModel):
    model_config = {
        "protected_namespaces": (),
        "json_schema_extra": {
            "example": {
                "predicted_price": 7500000,
                "price_per_sqft": 7500,
                "model_type": "Random Forest",
                "confidence": "High"
            }
        }
    }
    
    predicted_price: float = Field(..., description="Predicted price in NTD")
    price_per_sqft: float = Field(..., description="Price per square foot")
    model_type: str = Field(..., description="Model used for prediction")
    confidence: str = Field(..., description="Confidence level")


class BatchPredictionRequest(BaseModel):
    predictions: List[PredictionRequest]


class ModelInfoResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    
    model_type: str
    features: List[str]
    test_r2_score: float
    test_rmse: float
    test_mae: float


# API Endpoints
@app.get("/", tags=["General"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Housing Price Prediction API",
        "version": "1.0.0",
        "status": "active" if model else "error",
        "endpoints": {
            "predict": "/api/v1/predict",
            "batch_predict": "/api/v1/batch-predict",
            "model_info": "/api/v1/model-info",
            "health": "/health"
        }
    }


@app.get("/health", tags=["General"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if model else "unhealthy",
        "model_loaded": model is not None
    }


@app.post("/api/v1/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict(request: PredictionRequest):
    """
    Predict housing price for a single property
    
    - **bedrooms**: Number of bedrooms (1-10)
    - **bathrooms**: Number of bathrooms (1-10)
    - **area**: Area in square feet (100-5000)
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Calculate derived features
        room_bath_ratio = request.bedrooms / (request.bathrooms + 0.1)
        
        # Create input DataFrame
        input_data = pd.DataFrame([{
            'bedrooms': request.bedrooms,
            'bathrooms': request.bathrooms,
            'area': request.area,
            'room_bath_ratio': room_bath_ratio
        }])[feature_names]
        
        # Scale and predict
        input_scaled = scaler.transform(input_data)
        prediction = model.predict(input_scaled)[0]
        
        # Calculate confidence based on model metrics
        r2_score = metrics.get('test_r2', 0)
        if r2_score > 0.8:
            confidence = "High"
        elif r2_score > 0.6:
            confidence = "Medium"
        else:
            confidence = "Low"
        
        logger.info(f"Prediction: {prediction:,.0f} NTD for {request.bedrooms}BR/{request.bathrooms}BA/{request.area}sqft")
        
        return PredictionResponse(
            predicted_price=float(prediction),
            price_per_sqft=float(prediction / request.area),
            model_type=model_name,
            confidence=confidence
        )
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/api/v1/batch-predict", tags=["Prediction"])
async def batch_predict(request: BatchPredictionRequest):
    """
    Predict housing prices for multiple properties
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        results = []
        for pred_request in request.predictions:
            result = await predict(pred_request)
            results.append(result)
        
        return {
            "count": len(results),
            "predictions": results
        }
    
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")


@app.get("/api/v1/model-info", response_model=ModelInfoResponse, tags=["Model"])
async def get_model_info():
    """
    Get information about the loaded model
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return ModelInfoResponse(
        model_type=model_name,
        features=feature_names,
        test_r2_score=metrics.get('test_r2', 0),
        test_rmse=metrics.get('test_rmse', 0),
        test_mae=metrics.get('test_mae', 0)
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
