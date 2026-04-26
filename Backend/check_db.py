#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from nosql_db import get_db

db = get_db()

# Check posts collection
print("=== POSTS ===")
posts = list(db['posts'].find({}))
print(f"Total posts: {len(posts)}")
for post in posts:
    print(f"  - {post.get('title', 'No title')} by {post.get('author', 'Unknown')} (user_id: {post.get('user_id')})")

print("\n=== TRADES ===")
trades = list(db['trades'].find({}))
print(f"Total trades: {len(trades)}")
for trade in trades:
    print(f"  - From user {trade.get('requester_id')} to user {trade.get('owner_id')} (status: {trade.get('status')})")

print("\n=== USERS ===")
users = list(db['users'].find({}))
print(f"Total users: {len(users)}")
for user in users:
    print(f"  - {user.get('name', 'No name')} ({user.get('email', 'No email')})")
