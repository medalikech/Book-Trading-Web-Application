"""
Test API endpoints directly
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

# First, let's try to login and get a token
print("=" * 60)
print("TESTING API ENDPOINTS")
print("=" * 60)

# Try logging in to get a token (using user from database)
print("\n1. Testing login...")
try:
    login_data = {
        "email": "admin@example.com",
        "password": "admin123"
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        token = data.get('token')
        user_id = data.get('user_id')
        print(f"   [OK] Login successful! User ID: {user_id}")
        
        # Test /api/trades endpoint
        print("\n2. Testing GET /api/trades...")
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/trades", headers=headers)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            trades_data = response.json()
            print(f"   Response: {json.dumps(trades_data, indent=2)}")
        else:
            print(f"   [ERROR] Response: {response.text}")
        
        # Test /api/trades/my-trades endpoint
        print("\n3. Testing GET /api/trades/my-trades...")
        response = requests.get(f"{BASE_URL}/trades/my-trades", headers=headers)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            my_trades_data = response.json()
            print(f"   Response: {json.dumps(my_trades_data, indent=2)}")
        else:
            print(f"   [ERROR] Response: {response.text}")
    else:
        print(f"   [ERROR] Login failed: {response.text}")
        
except requests.exceptions.ConnectionError:
    print("   [ERROR] Cannot connect to backend server!")
    print("   Make sure the Flask server is running on http://localhost:5000")
except Exception as e:
    print(f"   [ERROR] {str(e)}")
