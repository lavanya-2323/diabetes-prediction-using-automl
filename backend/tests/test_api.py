import pytest
import requests
import pandas as pd
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint."""
    response = requests.get(f"{BASE_URL}/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "status" in data
    assert "model_loaded" in data
    assert data["model_loaded"] == True
    assert "total_predictions" in data
    assert "uptime" in data
    
    print("✅ Health check passed")

def test_model_info():
    """Test the model info endpoint."""
    response = requests.get(f"{BASE_URL}/model/info")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "model_type" in data
    assert "accuracy" in data
    assert "features_used" in data
    assert "training_samples" in data
    assert data["accuracy"] > 0.90  # Should be >90%
    
    print(f"✅ Model info passed - Accuracy: {data['accuracy']:.1%}")

def test_prediction_valid_input():
    """Test prediction with valid input."""
    test_data = {
        "glucose": 120.0,
        "bmi": 25.5,
        "age": 45,
        "blood_pressure": 120.0,
        "insulin": 15.0,
        "skin_thickness": 20.0,
        "pregnancies": 2
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=test_data)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "prediction" in data
    assert "probability" in data
    assert "confidence" in data
    assert "risk_level" in data
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)
    assert len(data["recommendations"]) > 0
    
    print(f"✅ Valid prediction test passed - Prediction: {data['prediction']}, Probability: {data['probability']:.3f}")

def test_prediction_minimal_input():
    """Test prediction with minimal required input."""
    test_data = {
        "glucose": 95.0,
        "bmi": 22.0,
        "age": 35
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=test_data)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "prediction" in data
    assert "probability" in data
    
    print(f"✅ Minimal input test passed - Prediction: {data['prediction']}, Probability: {data['probability']:.3f}")

def test_prediction_invalid_input():
    """Test prediction with invalid input."""
    test_data = {
        "glucose": -10.0,  # Invalid negative glucose
        "bmi": 25.5,
        "age": 45
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=test_data)
    
    # Should return error for invalid input
    assert response.status_code != 200
    
    print("✅ Invalid input test passed - Correctly rejected invalid data")

def test_explanation():
    """Test the explanation endpoint."""
    test_data = {
        "glucose": 150.0,
        "bmi": 30.0,
        "age": 55,
        "blood_pressure": 140.0
    }
    
    response = requests.post(f"{BASE_URL}/explain", json=test_data)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "feature_importance" in data
    assert "shap_values" in data
    assert "explanation_text" in data
    assert len(data["explanation_text"]) > 0
    
    print(f"✅ Explanation test passed - Generated explanation with {len(data['shap_values'])} SHAP values")

def test_batch_prediction():
    """Test batch prediction endpoint."""
    test_data = [
        {
            "glucose": 120.0,
            "bmi": 25.5,
            "age": 45
        },
        {
            "glucose": 95.0,
            "bmi": 22.0,
            "age": 35
        }
    ]
    
    response = requests.post(f"{BASE_URL}/batch-predict", json=test_data)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "results" in data
    assert "total_processed" in data
    assert len(data["results"]) == 2
    assert data["total_processed"] == 2
    
    for result in data["results"]:
        assert "patient_id" in result
        assert "prediction" in result
        assert "probability" in result
    
    print(f"✅ Batch prediction test passed - Processed {data['total_processed']} patients")

def test_edge_cases():
    """Test edge cases and boundary values."""
    edge_cases = [
        {
            "name": "High glucose, normal BMI",
            "data": {
                "glucose": 200.0,
                "bmi": 23.0,
                "age": 40
            }
        },
        {
            "name": "Normal glucose, high BMI",
            "data": {
                "glucose": 90.0,
                "bmi": 35.0,
                "age": 50
            }
        },
        {
            "name": "Low glucose, young age",
            "data": {
                "glucose": 70.0,
                "bmi": 20.0,
                "age": 25
            }
        }
    ]
    
    for case in edge_cases:
        response = requests.post(f"{BASE_URL}/predict", json=case["data"])
        assert response.status_code == 200
        data = response.json()
        
        assert "prediction" in data
        assert "probability" in data
        assert 0 <= data["probability"] <= 1
        
        print(f"✅ Edge case '{case['name']}' passed - Prediction: {data['prediction']}, Prob: {data['probability']:.3f}")

def run_all_tests():
    """Run all tests and provide summary."""
    print("🧪 Starting Diabetes Prediction API Tests")
    print("=" * 50)
    
    try:
        test_health_check()
        test_model_info()
        test_prediction_valid_input()
        test_prediction_minimal_input()
        test_prediction_invalid_input()
        test_explanation()
        test_batch_prediction()
        test_edge_cases()
        
        print("=" * 50)
        print("🎉 All tests passed successfully!")
        print("\n📊 Test Summary:")
        print("  ✅ Health Check - API is responsive and models loaded")
        print("  ✅ Model Info - High accuracy ensemble model detected")
        print("  ✅ Single Prediction - Real-time predictions working")
        print("  ✅ Input Validation - Proper error handling")
        print("  ✅ Model Explainability - SHAP explanations available")
        print("  ✅ Batch Processing - Multiple predictions supported")
        print("  ✅ Edge Cases - Robust handling of various scenarios")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        raise

if __name__ == "__main__":
    run_all_tests()
