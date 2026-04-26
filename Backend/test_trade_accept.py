#!/usr/bin/env python3
"""
Test the trade accept endpoint
"""
import requests
import json

BASE_URL = 'http://localhost:5000'

# Login as admin
login_data = {
    'email': 'admin@gmail.com',
    'password': 'admin123'
}

print("1. Logging in as admin...")
try:
    resp = requests.post(f'{BASE_URL}/api/auth/login', json=login_data)
    if resp.status_code == 200:
        data = resp.json()
        token = data['token']
        user_id = data['user_id']
        print(f"   Login successful! User ID: {user_id}")
        print(f"   Token: {token[:50]}...")
    else:
        print(f"   Login failed: {resp.status_code} - {resp.text}")
        exit(1)
except Exception as e:
    print(f"   Error: {e}")
    exit(1)

# Test accept trade endpoint
print("\n2. Testing /api/trades/2/accept endpoint...")
headers = {'Authorization': f'Bearer {token}'}
try:
    resp = requests.post(f'{BASE_URL}/api/trades/2/accept', headers=headers)
    print(f"   Status Code: {resp.status_code}")
    print(f"   Response: {resp.text}")
    if resp.status_code == 200 or resp.status_code == 201:
        print("   SUCCESS!")
    else:
        print("   FAILED!")
except Exception as e:
    print(f"   Error: {e}")

print("\nDone!")
