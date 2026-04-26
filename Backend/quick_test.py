#!/usr/bin/env python3
"""Quick test of accept trade endpoint"""
import requests
import json

url = 'http://localhost:5000'

# 1. Login
print("Logging in...")
resp = requests.post(f'{url}/api/auth/login', json={'email': 'admin@gmail.com', 'password': 'admin123'})
if resp.status_code != 200:
    print(f"Login failed: {resp.text}")
    exit(1)

token = resp.json()['token']
user_id = resp.json()['user_id']
print(f"✓ Logged in as user {user_id}")

# 2. Try to accept trade 2
print("\nAttempting to accept trade #2...")
headers = {'Authorization': f'Bearer {token}'}
resp = requests.post(f'{url}/api/trades/2/accept', headers=headers)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text}")

if resp.status_code == 200:
    print("✓ Trade accepted successfully!")
else:
    print(f"✗ Trade acceptance failed")
