"""
Migrate database schema - add is_admin column to users table
"""
import mysql.connector
from mysql.connector import Error

def migrate_db():
    """Add is_admin column to users table if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='book_trading'
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Check if column exists
            cursor.execute("""
                SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME = 'users' AND COLUMN_NAME = 'is_admin'
            """)
            
            if cursor.fetchone() is None:
                # Column doesn't exist, add it
                cursor.execute("""
                    ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0
                """)
                connection.commit()
                print("Added is_admin column to users table")
            else:
                print("is_admin column already exists")
            
            cursor.close()
            connection.close()
            return True
    except Error as e:
        print(f"Error: {e}")
        return False

if __name__ == '__main__':
    migrate_db()
