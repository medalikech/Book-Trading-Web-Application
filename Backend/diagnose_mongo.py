#!/usr/bin/env python3
"""
Diagnostic script to help identify MongoDB Atlas connection issues.
"""

import os
import json
from urllib.parse import quote_plus

print("\n" + "="*70)
print("MongoDB Atlas Connection Diagnostics")
print("="*70 + "\n")

# 1. Check environment variables
print("1️⃣  Checking environment variables...")
mongo_uri = os.environ.get("MONGO_URI")
mongo_dbname = os.environ.get("MONGO_DBNAME")

if mongo_uri:
    print(f"   ✓ MONGO_URI is set")
    print(f"     (masked): mongodb+srv://***:***@{mongo_uri.split('@')[1] if '@' in mongo_uri else 'UNKNOWN'}")
else:
    print("   ✗ MONGO_URI is NOT set")

if mongo_dbname:
    print(f"   ✓ MONGO_DBNAME is set: {mongo_dbname}")
else:
    print("   ✗ MONGO_DBNAME is NOT set")

# 2. Test with different password encodings
print("\n2️⃣  Testing different password encoding approaches...\n")

test_cases = [
    {
        "name": "Plain text password (might fail)",
        "password": "fon£1HMrwAUUcyyu",
        "encoded": "fon£1HMrwAUUcyyu"
    },
    {
        "name": "URL-encoded UTF-8 (£ = %C2%A3)",
        "password": "fon£1HMrwAUUcyyu",
        "encoded": "fon%C2%A31HMrwAUUcyyu"
    },
    {
        "name": "URL-encoded simple (£ = %A3)",
        "password": "fon£1HMrwAUUcyyu",
        "encoded": "fon%A31HMrwAUUcyyu"
    },
    {
        "name": "Using quote_plus from urllib",
        "password": "fon£1HMrwAUUcyyu",
        "encoded": quote_plus("fon£1HMrwAUUcyyu")
    },
]

for i, case in enumerate(test_cases, 1):
    print(f"   {i}. {case['name']}")
    print(f"      Encoded: {case['encoded']}\n")

# 3. Connection string examples
print("\n3️⃣  MongoDB Atlas Connection String Examples:\n")

examples = [
    {
        "encoding": "URL-encoded UTF-8 (recommended)",
        "uri": "mongodb+srv://mohamedalikekhrid120_db_user:fon%C2%A31HMrwAUUcyyu@tradingbook.daxwp5k.mongodb.net/?retryWrites=true&w=majority"
    },
    {
        "encoding": "URL-encoded simple",
        "uri": "mongodb+srv://mohamedalikekhrid120_db_user:fon%A31HMrwAUUcyyu@tradingbook.daxwp5k.mongodb.net/?retryWrites=true&w=majority"
    },
]

for ex in examples:
    print(f"   {ex['encoding']}:")
    print(f"   {ex['uri']}\n")

# 4. Troubleshooting steps
print("\n4️⃣  Troubleshooting Steps:\n")
print("   a) Verify your IP is whitelisted:")
print("      → Go to MongoDB Atlas → Network Access (or IP Allowlist)")
print("      → Make sure your current IP appears in the list")
print("      → Or add 0.0.0.0/0 for testing (NOT for production!)\n")

print("   b) Verify username/password:")
print("      → Go to MongoDB Atlas → Database Access")
print("      → Check if user 'mohamedalikekhrid120_db_user' exists")
print("      → Try resetting the password and copying it directly from Atlas\n")

print("   c) Test with PyMongo directly:")
print("      → Try connecting in Python directly with different encodings")
print("      → Use: from pymongo import MongoClient\n")

print("   d) Check cluster URL:")
print("      → Verify the cluster is: tradingbook.daxwp5k")
print("      → Go to MongoDB Atlas → Connect → Choose a connection method")
print("      → Copy the connection string directly from the UI\n")

# 5. Try a direct connection attempt with different encodings
print("\n5️⃣  Attempting connection with different encodings...\n")

from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, OperationFailure

encodings = [
    ("fon%C2%A31HMrwAUUcyyu", "UTF-8 URL-encoded"),
    ("fon%A31HMrwAUUcyyu", "Simple URL-encoded"),
]

for encoded_pass, label in encodings:
    uri = f"mongodb+srv://mohamedalikekhrid120_db_user:{encoded_pass}@tradingbook.daxwp5k.mongodb.net/?retryWrites=true&w=majority"
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print(f"   ✓ SUCCESS with {label}!")
        print(f"     Connection string: {uri}\n")
        client.close()
        break
    except (ServerSelectionTimeoutError, OperationFailure) as e:
        print(f"   ✗ Failed with {label}")
        print(f"     Error: {str(e)[:80]}...\n")
    except Exception as e:
        print(f"   ✗ Failed with {label}")
        print(f"     Unexpected error: {str(e)[:80]}...\n")

print("="*70 + "\n")
