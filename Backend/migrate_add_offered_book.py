"""
Migration script to add offered_book_title column to trades table
"""
from db import Database

db = Database()
if db.connect():
    print("=" * 60)
    print("ADDING offered_book_title COLUMN TO TRADES TABLE")
    print("=" * 60)
    
    try:
        connection = db.get_connection()
        cursor = connection.cursor()
        
        # Add the new column
        cursor.execute("""
            ALTER TABLE trades 
            ADD COLUMN IF NOT EXISTS offered_book_title VARCHAR(255) AFTER book_title
        """)
        
        connection.commit()
        print("\n[OK] Column 'offered_book_title' added successfully!")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        print("Note: If column already exists, this is expected.")
    
    db.disconnect()
else:
    print("[ERROR] Could not connect to database")
