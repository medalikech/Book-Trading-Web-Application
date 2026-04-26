"""
Initialize admin user in the database
Run this script once to add the default admin user
"""
from db import Database
from werkzeug.security import generate_password_hash

def init_admin():
    """Create default admin user"""
    db = Database(
        host='localhost',
        user='root',
        password='',
        database='book_trading'
    )
    
    if db.connect():
        # Check if admin already exists
        admin = db.fetch_one('SELECT id FROM users WHERE email = %s', ('admin@gmail.com',))
        
        if admin:
            print("Admin user already exists!")
            db.disconnect()
            return
        
        # Hash password
        hashed_password = generate_password_hash('admin123')
        
        # Insert admin user
        admin_id = db.insert('users', {
            'name': 'admin',
            'email': 'admin@gmail.com',
            'password': hashed_password,
            'is_admin': 1
        })
        
        if admin_id:
            print(f"Admin user created successfully! ID: {admin_id}")
        else:
            print("Error creating admin user")
        
        db.disconnect()
    else:
        print("Failed to connect to database")

if __name__ == '__main__':
    init_admin()
