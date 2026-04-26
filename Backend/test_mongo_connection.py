#!/usr/bin/env python3
"""
Test MongoDB Atlas connection.
Run this script to verify your MongoDB connection before starting the app.

Usage:
    python test_mongo_connection.py
    
Or with custom connection string:
    export MONGO_URI="mongodb+srv://user:pass@cluster.mongodb.net"
    python test_mongo_connection.py
"""

import os
import sys
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, OperationFailure

def test_connection():
    """Test MongoDB connection with detailed diagnostics."""
    
    # Get connection string from environment or from a local .env PowerShell snippet
    mongo_uri = os.environ.get("MONGO_URI")
    mongo_dbname = os.environ.get("MONGO_DBNAME")

    # If environment variables not set, try to parse Backend/.env (PowerShell style)
    if not mongo_uri or not mongo_dbname:
        try:
            env_path = os.path.join(os.path.dirname(__file__), '.env')
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith('#'):
                            continue
                        if 'MONGO_URI' in line and '=' in line and not mongo_uri:
                            parts = line.split('=', 1)[1].strip()
                            if parts.startswith('"') or parts.startswith("'"):
                                mongo_uri = parts.strip().strip('"').strip("'")
                            else:
                                mongo_uri = parts
                        if 'MONGO_DBNAME' in line and '=' in line and not mongo_dbname:
                            parts = line.split('=', 1)[1].strip()
                            if parts.startswith('"') or parts.startswith("'"):
                                mongo_dbname = parts.strip().strip('"').strip("'")
                            else:
                                mongo_dbname = parts
        except Exception:
            pass

    mongo_uri = mongo_uri or "mongodb://localhost:27017"
    mongo_dbname = mongo_dbname or "book_trading"
    
    print("=" * 70)
    print("MongoDB Connection Test")
    print("=" * 70)
    print(f"\n📍 Connection String (masked): {mask_connection_string(mongo_uri)}")
    print(f"🗄️  Database Name: {mongo_dbname}")
    print()
    
    # Test 1: Basic connection
    print("1️⃣  Testing basic connection...")
    try:
        # Avoid duplicating tlsAllowInvalidCertificates parameter if present
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        print("   ✓ MongoClient created successfully")
    except Exception as e:
        print(f"   ✗ Failed to create MongoClient: {e}")
        return False
    
    # Test 2: Server info (connectivity)
    print("\n2️⃣  Testing server connectivity...")
    try:
        info = client.server_info()
        print(f"   ✓ Connected to MongoDB Server")
        print(f"   • Version: {info.get('version', 'unknown')}")
    except ServerSelectionTimeoutError as e:
        print(f"   ✗ Connection timeout: Could not reach MongoDB server")
        print(f"   • Check if your IP is whitelisted in Atlas")
        print(f"   • Check if the cluster name is correct")
        return False
    except Exception as e:
        print(f"   ✗ Connection failed: {e}")
        return False
    
    # Test 3: Database selection
    print(f"\n3️⃣  Testing database selection ({mongo_dbname})...")
    try:
        db = client[mongo_dbname]
        print(f"   ✓ Database '{mongo_dbname}' selected")
    except Exception as e:
        print(f"   ✗ Failed to select database: {e}")
        return False
    
    # Test 4: Collection creation and insert
    print("\n4️⃣  Testing write permission (insert test document)...")
    try:
        test_coll = db['connection_test']
        result = test_coll.insert_one({'test': 'success', 'timestamp': '2025-12-09'})
        print(f"   ✓ Insert successful")
        print(f"   • Document ID: {result.inserted_id}")
    except OperationFailure as e:
        print(f"   ✗ Permission denied: {e}")
        print(f"   • Check if your database user has write permissions")
        return False
    except Exception as e:
        print(f"   ✗ Insert failed: {e}")
        return False
    
    # Test 5: Read operation
    print("\n5️⃣  Testing read permission (find test document)...")
    try:
        found = test_coll.find_one({'test': 'success'})
        if found:
            print(f"   ✓ Read successful")
            print(f"   • Found document: {found}")
        else:
            print(f"   ✗ Document not found")
            return False
    except Exception as e:
        print(f"   ✗ Read failed: {e}")
        return False
    
    # Test 6: List collections
    print("\n6️⃣  Listing collections in database...")
    try:
        collections = db.list_collection_names()
        print(f"   ✓ Collections found: {len(collections)}")
        for coll in collections:
            count = db[coll].estimated_document_count()
            print(f"   • {coll}: {count} document(s)")
    except Exception as e:
        print(f"   ✗ Failed to list collections: {e}")
        return False
    
    # Test 7: Clean up
    print("\n7️⃣  Cleaning up test document...")
    try:
        test_coll.delete_one({'test': 'success'})
        print(f"   ✓ Test document deleted")
    except Exception as e:
        print(f"   ⚠ Warning: Could not delete test document: {e}")
    
    # Close connection
    try:
        client.close()
        print("\n8️⃣  Closing connection...")
        print(f"   ✓ Connection closed cleanly")
    except Exception as e:
        print(f"   ⚠ Warning: {e}")
    
    return True


def mask_connection_string(uri: str) -> str:
    """Mask sensitive parts of connection string for display."""
    if uri.startswith("mongodb+srv://"):
        # mongodb+srv://user:pass@cluster.mongodb.net
        parts = uri.split("@")
        if len(parts) == 2:
            return f"mongodb+srv://***:***@{parts[1]}"
    elif uri.startswith("mongodb://"):
        # mongodb://user:pass@host:port
        parts = uri.split("@")
        if len(parts) == 2:
            return f"mongodb://***:***@{parts[1]}"
    return uri


if __name__ == '__main__':
    print()
    success = test_connection()
    print("\n" + "=" * 70)
    
    if success:
        print("✓ All tests passed! MongoDB connection is working.")
        print("\nYou can now start the Flask app:")
        print("  python app.py")
        sys.exit(0)
    else:
        print("✗ Connection test failed. Please check the errors above.")
        print("\nQuick troubleshooting:")
        print("  1. Verify MONGO_URI environment variable is set correctly")
        print("  2. Check if your IP is whitelisted in MongoDB Atlas")
        print("  3. Verify the username and password are correct")
        print("  4. Ensure the cluster name matches your Atlas setup")
        sys.exit(1)
