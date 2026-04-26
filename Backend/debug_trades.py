"""
Debug script to check trades data and API endpoints
"""
from db import Database

# Connect to database
db = Database()
if db.connect():
    print("=" * 60)
    print("CHECKING TRADES DATABASE")
    print("=" * 60)
    
    # Check if trades table exists and get all trades
    trades = db.fetch_all('SELECT * FROM trades ORDER BY created_at DESC')
    
    if trades:
        print(f"\n[OK] Found {len(trades)} trades in database:\n")
        for trade in trades:
            print(f"  Trade ID: {trade['id']}")
            print(f"  From User: {trade['from_user_id']}")
            print(f"  To User: {trade['to_user_id']}")
            print(f"  Book: {trade['book_title']}")
            print(f"  Status: {trade['status']}")
            print(f"  Created: {trade['created_at']}")
            print("-" * 40)
    else:
        print("\n[ERROR] No trades found in database")
        print("\nLet's check users to see if we have any:")
        users = db.fetch_all('SELECT id, name, email FROM users')
        if users:
            print(f"\n[OK] Found {len(users)} users:")
            for user in users:
                print(f"  User ID {user['id']}: {user['name']} ({user['email']})")
        else:
            print("\n[ERROR] No users found either")
    
    # Check posts
    print("\n" + "=" * 60)
    print("CHECKING POSTS")
    print("=" * 60)
    posts = db.fetch_all('SELECT * FROM posts')
    if posts:
        print(f"\n[OK] Found {len(posts)} posts:")
        for post in posts:
            print(f"  Post ID {post['id']}: {post['title']} (by user {post['user_id']})")
    else:
        print("\n[ERROR] No posts found")
    
    db.disconnect()
else:
    print("[ERROR] Failed to connect to database")
