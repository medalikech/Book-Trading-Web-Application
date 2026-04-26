#!/usr/bin/env python3
"""Test script to check API and database"""

from db import Database
import json

# Initialize database
db = Database(
    host='localhost',
    user='root',
    password='',
    database='book_trading'
)

# Connect to database
if db.connect():
    print("✓ Connected to database\n")
    
    # Check tables
    print("=== Checking Tables ===")
    tables = db.fetch_all("SHOW TABLES")
    if tables:
        print("Tables found:")
        for table in tables:
            print(f"  - {list(table.values())[0]}")
    
    # Check users
    print("\n=== Users in Database ===")
    users = db.fetch_all("SELECT id, name, email FROM users")
    if users:
        print(f"Total users: {len(users)}")
        for user in users:
            print(f"  ID: {user['id']}, Name: {user['name']}, Email: {user['email']}")
    else:
        print("No users found")
    
    # Check posts
    print("\n=== Posts in Database ===")
    posts = db.fetch_all("SELECT * FROM posts ORDER BY created_at DESC")
    if posts:
        print(f"Total posts: {len(posts)}")
        for post in posts:
            print(f"  ID: {post['id']}, Title: {post['title']}, User ID: {post['user_id']}")
            print(f"    Description: {post['description']}")
    else:
        print("No posts found")
    
    # Test API response format
    print("\n=== Test API Response Format ===")
    print("API will return posts like this:")
    print(json.dumps(posts or [], indent=2, default=str))
    
    db.disconnect()
else:
    print("✗ Failed to connect to database")
