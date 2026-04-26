"""
Check users in database
"""
from db import Database

db = Database()
if db.connect():
    users = db.fetch_all('SELECT id, name, email, is_admin FROM users')
    print("USERS IN DATABASE:")
    print("=" * 60)
    if users:
        for user in users:
            admin_status = "ADMIN" if user['is_admin'] else "USER"
            print(f"ID: {user['id']} | {user['name']} | {user['email']} | {admin_status}")
    else:
        print("No users found")
    db.disconnect()
