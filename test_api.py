"""
Simple API test script
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8080"

def test_root():
    """Test root endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✓ Root endpoint: {response.status_code}")
        print(f"  Response: {response.json()}\n")
        return True
    except Exception as e:
        print(f"✗ Root endpoint failed: {e}\n")
        return False

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✓ Health check: {response.status_code}")
        print(f"  Response: {response.json()}\n")
        return True
    except Exception as e:
        print(f"✗ Health check failed: {e}\n")
        return False

def test_predict():
    """Test prediction endpoint"""
    try:
        data = {
            "bedrooms": 3,
            "bathrooms": 2,
            "area": 1000
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/predict",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        print(f"✓ Prediction: {response.status_code}")
        print(f"  Response: {response.json()}\n")
        return True
    except Exception as e:
        print(f"✗ Prediction failed: {e}\n")
        return False

def test_model_info():
    """Test model info endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/model-info")
        print(f"✓ Model info: {response.status_code}")
        print(f"  Response: {response.json()}\n")
        return True
    except Exception as e:
        print(f"✗ Model info failed: {e}\n")
        return False

if __name__ == "__main__":
    print("="*60)
    print("API Testing")
    print("="*60)
    print(f"Testing API at: {BASE_URL}\n")
    
    results = []
    results.append(("Root", test_root()))
    results.append(("Health", test_health()))
    results.append(("Predict", test_predict()))
    results.append(("Model Info", test_model_info()))
    
    print("="*60)
    print("Summary")
    print("="*60)
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name:15s}: {status}")
    
    total = len(results)
    passed = sum(1 for _, r in results if r)
    print(f"\nTotal: {passed}/{total} tests passed")
