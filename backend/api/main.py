from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
import joblib
import logging
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from preprocessor import DiabetesPreprocessor
from model_explainer import ModelExplainer
from automl_trainer import AutoMLTrainer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Diabetes Prediction API",
    description="AutoML-powered diabetes prediction system with real-time predictions and model explainability",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models
preprocessor = None
model = None
explainer = None
model_info = {}

# Pydantic models for request/response
class PatientData(BaseModel):
    """Patient data model for diabetes prediction."""
    glucose: float = Field(..., gt=0, le=400, description="Glucose level (mg/dL)")
    bmi: float = Field(..., gt=10, le=60, description="Body Mass Index")
    age: int = Field(..., ge=1, le=120, description="Age in years")
    blood_pressure: Optional[float] = Field(None, gt=30, le=250, description="Blood pressure (mmHg)")
    insulin: Optional[float] = Field(None, ge=0, description="Insulin level (μU/mL)")
    skin_thickness: Optional[float] = Field(None, ge=0, description="Skin thickness (mm)")
    pregnancies: Optional[int] = Field(None, ge=0, le=20, description="Number of pregnancies")

class PredictionResponse(BaseModel):
    """Prediction response model."""
    prediction: int = Field(..., description="Diabetes prediction (0=No, 1=Yes)")
    probability: float = Field(..., ge=0, le=1, description="Probability of diabetes")
    confidence: str = Field(..., description="Confidence level")
    risk_level: str = Field(..., description="Risk level assessment")
    recommendations: List[str] = Field(..., description="Health recommendations")

class ExplanationResponse(BaseModel):
    """Model explanation response."""
    feature_importance: Dict[str, float] = Field(..., description="Feature importance scores")
    shap_values: Dict[str, float] = Field(..., description="SHAP values for the prediction")
    top_positive_features: Dict[str, float] = Field(..., description="Features increasing diabetes risk")
    top_negative_features: Dict[str, float] = Field(..., description="Features decreasing diabetes risk")
    explanation_text: str = Field(..., description="Plain text explanation")

class ModelInfoResponse(BaseModel):
    """Model information response."""
    model_type: str = Field(..., description="Type of model used")
    accuracy: float = Field(..., description="Model accuracy")
    features_used: List[str] = Field(..., description="Features used by the model")
    training_samples: int = Field(..., description="Number of training samples")
    last_updated: str = Field(..., description="Last model update timestamp")

class HealthMetrics(BaseModel):
    """System health metrics."""
    status: str = Field(..., description="API status")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    total_predictions: int = Field(..., description="Total predictions made")
    uptime: str = Field(..., description="System uptime")

# Global prediction counter
prediction_counter = 0
start_time = None

@app.on_event("startup")
async def startup_event():
    """Initialize models on startup."""
    global preprocessor, model, explainer, model_info, start_time
    import time
    start_time = time.time()
    
    try:
        logger.info("Loading models and preprocessors...")
        
        # Load preprocessor
        preprocessor_path = Path(__file__).parent.parent.parent / 'models' / 'preprocessor.joblib'
        if preprocessor_path.exists():
            try:
                logger.info(f"Loading preprocessor from {preprocessor_path}")
                preprocessor = joblib.load(str(preprocessor_path))
                logger.info(f"Preprocessor loaded successfully. Selected features: {preprocessor.selected_features}")
                
            except Exception as e:
                logger.error(f"Preprocessor loading failed: {str(e)}")
                raise
        else:
            raise FileNotFoundError(f"Preprocessor not found at {preprocessor_path}")
        
        # Load model
        model_path = Path(__file__).parent.parent.parent / 'models' / 'best_model.joblib'
        if model_path.exists():
            model = joblib.load(str(model_path))
            logger.info("Model loaded successfully")
        else:
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        # Initialize explainer
        try:
            explainer = ModelExplainer(
                model, 
                preprocessor, 
                preprocessor.selected_features
            )
            logger.info("Model explainer initialized")
        except Exception as e:
            logger.warning(f"Explainer initialization failed: {str(e)}")
            explainer = None
        
        # Load model info
        history_path = Path(__file__).parent.parent.parent / 'models' / 'training_history.joblib'
        if history_path.exists():
            training_history = joblib.load(str(history_path))
            if 'ensemble' in training_history and 'metrics' in training_history['ensemble']:
                model_info = training_history['ensemble']['metrics']
            else:
                # Find best model from history
                best_model = max(training_history.items(), key=lambda x: x[1].get('accuracy', 0))
                model_info = best_model[1]
        
        logger.info("All models loaded successfully!")
        
    except Exception as e:
        logger.error(f"Failed to load models: {str(e)}")
        raise

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint."""
    return {
        "message": "Diabetes Prediction API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthMetrics)
async def health_check():
    """Health check endpoint."""
    import time
    uptime = time.time() - start_time if start_time else 0
    
    return HealthMetrics(
        status="healthy" if model is not None else "unhealthy",
        model_loaded=model is not None,
        total_predictions=prediction_counter,
        uptime=f"{uptime:.2f} seconds"
    )

@app.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    """Get model information."""
    if not model_info:
        raise HTTPException(status_code=503, detail="Model information not available")
    
    return ModelInfoResponse(
        model_type=type(model).__name__,
        accuracy=model_info.get('accuracy', 0.0),
        features_used=preprocessor.selected_features if preprocessor else [],
        training_samples=60139,  # From our training data
        last_updated="2024-01-09"  # Update with actual timestamp
    )

@app.post("/predict", response_model=PredictionResponse)
async def predict_diabetes(patient_data: PatientData):
    """Predict diabetes from patient data."""
    global prediction_counter
    
    if model is None or preprocessor is None:
        raise HTTPException(status_code=503, detail="Model not available")
    
    try:
        # Convert to DataFrame with basic features
        input_data = patient_data.dict()
        
        # Fill optional fields with 0 if not provided
        if input_data.get('blood_pressure') is None:
            input_data['blood_pressure'] = 0
        if input_data.get('insulin') is None:
            input_data['insulin'] = 0
        if input_data.get('skin_thickness') is None:
            input_data['skin_thickness'] = 0
        if input_data.get('pregnancies') is None:
            input_data['pregnancies'] = 0
        
        input_df = pd.DataFrame([input_data])
        
        # Preprocess the input - this will engineer features and scale them
        processed_input, _ = preprocessor.preprocess_data(input_df, is_training=False)
        
        # Convert to numpy array to avoid sklearn version conflicts with feature names
        processed_input_array = processed_input.values if isinstance(processed_input, pd.DataFrame) else processed_input
        
        # Make prediction
        prediction = model.predict(processed_input_array)[0]
        
        # Get probability if available
        probability = 0.5
        if hasattr(model, 'predict_proba'):
            probability = model.predict_proba(processed_input_array)[0][1]
        
        # Determine confidence and risk level
        if probability >= 0.8:
            confidence = "High"
            risk_level = "High Risk"
        elif probability >= 0.6:
            confidence = "Medium"
            risk_level = "Moderate Risk"
        elif probability >= 0.4:
            confidence = "Low"
            risk_level = "Low Risk"
        else:
            confidence = "Very Low"
            risk_level = "Very Low Risk"
        
        # Generate recommendations
        recommendations = generate_recommendations(patient_data, prediction, probability)
        
        prediction_counter += 1
        
        return PredictionResponse(
            prediction=int(prediction),
            probability=float(probability),
            confidence=confidence,
            risk_level=risk_level,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/explain", response_model=ExplanationResponse)
async def explain_prediction(patient_data: PatientData):
    """Explain a prediction with SHAP values."""
    if explainer is None:
        raise HTTPException(status_code=503, detail="Explainer not available")
    
    try:
        # Convert to DataFrame with basic features
        input_data = patient_data.dict()
        
        # Fill optional fields with 0 if not provided
        if input_data.get('blood_pressure') is None:
            input_data['blood_pressure'] = 0
        if input_data.get('insulin') is None:
            input_data['insulin'] = 0
        if input_data.get('skin_thickness') is None:
            input_data['skin_thickness'] = 0
        if input_data.get('pregnancies') is None:
            input_data['pregnancies'] = 0
        
        input_df = pd.DataFrame([input_data])
        
        # Preprocess the input
        processed_input, _ = preprocessor.preprocess_data(input_df, is_training=False)
        
        # Get explanation
        explanation = explainer.explain_single_prediction(processed_input.iloc[0], 'shap')
        
        if 'error' in explanation:
            raise HTTPException(status_code=500, detail=explanation['error'])
        
        # Get feature importance
        feature_importance = explainer.get_feature_importance(processed_input)
        
        # Generate explanation text
        explanation_text = generate_explanation_text(patient_data, explanation)
        
        return ExplanationResponse(
            feature_importance=feature_importance.get('builtin', {}).to_dict() if feature_importance.get('builtin') is not None else {},
            shap_values=explanation.get('feature_contributions', {}),
            top_positive_features=explanation.get('top_positive_features', {}),
            top_negative_features=explanation.get('top_negative_features', {}),
            explanation_text=explanation_text
        )
        
    except Exception as e:
        logger.error(f"Explanation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")

@app.post("/batch-predict")
async def batch_predict(patient_data_list: List[PatientData]):
    """Batch prediction for multiple patients."""
    if model is None or preprocessor is None:
        raise HTTPException(status_code=503, detail="Model not available")
    
    try:
        # Convert to DataFrame with basic features
        data_list = []
        for data in patient_data_list:
            input_data = data.dict()
            # Fill optional fields with 0 if not provided
            if input_data.get('blood_pressure') is None:
                input_data['blood_pressure'] = 0
            if input_data.get('insulin') is None:
                input_data['insulin'] = 0
            if input_data.get('skin_thickness') is None:
                input_data['skin_thickness'] = 0
            if input_data.get('pregnancies') is None:
                input_data['pregnancies'] = 0
            data_list.append(input_data)
        
        input_df = pd.DataFrame(data_list)
        
        # Preprocess the input
        processed_input, _ = preprocessor.preprocess_data(input_df, is_training=False)
        
        # Convert to numpy array to avoid sklearn version conflicts with feature names
        processed_input_array = processed_input.values if isinstance(processed_input, pd.DataFrame) else processed_input
        
        # Make predictions
        predictions = model.predict(processed_input_array)
        
        # Get probabilities if available
        probabilities = [0.5] * len(predictions)
        if hasattr(model, 'predict_proba'):
            probabilities = model.predict_proba(processed_input_array)[:, 1]
        
        # Create response
        results = []
        for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
            results.append({
                "patient_id": i + 1,
                "prediction": int(pred),
                "probability": float(prob)
            })
        
        prediction_counter += len(patient_data_list)
        
        return {"results": results, "total_processed": len(patient_data_list)}
        
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")

def generate_recommendations(patient_data: PatientData, prediction: int, probability: float) -> List[str]:
    """Generate personalized health recommendations."""
    recommendations = []
    
    if prediction == 1:  # Diabetes predicted
        recommendations.extend([
            "Consult with a healthcare provider immediately for proper diagnosis and treatment planning",
            "Monitor blood glucose levels regularly as advised by your doctor",
            "Follow a diabetes-friendly diet with controlled carbohydrate intake",
            "Engage in regular physical activity (30 minutes of moderate exercise most days)",
            "Maintain a healthy weight and BMI"
        ])
        
        if patient_data.glucose > 126:
            recommendations.append("Your glucose level is high - immediate medical attention recommended")
        
        if patient_data.bmi > 30:
            recommendations.append("Weight management is crucial - consider consulting a dietitian")
            
    else:  # No diabetes predicted
        recommendations.extend([
            "Continue maintaining a healthy lifestyle",
            "Schedule regular health check-ups (annually or as recommended)",
            "Maintain a balanced diet rich in fruits, vegetables, and whole grains",
            "Engage in regular physical activity to maintain healthy weight"
        ])
        
        if patient_data.glucose > 100:
            recommendations.append("Monitor glucose levels - consider reducing sugar intake")
        
        if patient_data.bmi > 25:
            recommendations.append("Consider weight management to reduce diabetes risk")
    
    # Age-specific recommendations
    if patient_data.age > 45:
        recommendations.append("Regular diabetes screening is especially important for adults over 45")
    
    return recommendations

def generate_explanation_text(patient_data: PatientData, explanation: Dict[str, Any]) -> str:
    """Generate plain text explanation of the prediction."""
    try:
        prediction = explanation.get('prediction', 0)
        probability = explanation.get('prediction_proba', [0.5, 0.5])[1]
        
        if prediction == 1:
            text = f"The model predicts diabetes with {probability:.1%} probability. "
            
            # Add key contributing factors
            positive_features = explanation.get('top_positive_features', {})
            if positive_features:
                top_factor = list(positive_features.keys())[0]
                text += f"The main risk factor identified is {top_factor}. "
            
            text += "Immediate medical consultation is recommended for proper diagnosis and treatment."
        else:
            text = f"The model predicts no diabetes with {1-probability:.1%} confidence. "
            
            # Add protective factors
            negative_features = explanation.get('top_negative_features', {})
            if negative_features:
                top_factor = list(negative_features.keys())[0]
                text += f"The main protective factor identified is {top_factor}. "
            
            text += "Continue maintaining a healthy lifestyle and regular health monitoring."
        
        return text
        
    except Exception as e:
        logger.error(f"Error generating explanation text: {str(e)}")
        return "Explanation generation failed. Please consult with healthcare provider."

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
