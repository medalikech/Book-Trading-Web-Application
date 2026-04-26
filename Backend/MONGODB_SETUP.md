#!/usr/bin/env python3
"""
Setup instructions for MongoDB Atlas connection
"""

print("""
╔════════════════════════════════════════════════════════════════════════╗
║           MongoDB Atlas Connection Setup Instructions                   ║
╚════════════════════════════════════════════════════════════════════════╝

📌 CURRENT STATUS:
   ✓ Backend app configured for MongoDB Atlas
   ✓ Connection string prepared with correct credentials
   ✗ Connection failing due to IP Whitelist or credential issue

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 STEP 1: Fix IP Whitelist (Most Common Issue)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Log in to MongoDB Atlas: https://cloud.mongodb.com
2. Select your project "tradingbook"
3. Go to: Security → Network Access (or IP Allowlist)
4. Click "Add IP Address"
5. Choose one of these options:

   Option A (FOR TESTING ONLY - NOT SECURE):
   ├─ Click "Allow Access from Anywhere"
   └─ Enter 0.0.0.0/0 and confirm

   Option B (RECOMMENDED - MORE SECURE):
   ├─ Find your current public IP from: https://www.whatismyipaddress.com
   └─ Add only your IP address

6. Click "Confirm"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔐 STEP 2: Verify Database Credentials
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Go to: Security → Database Access
2. Find user "mohamedalikekhrid120_db_user"
3. Verify it exists. If not:
   ├─ Click "Add New User"
   ├─ Username: mohamedalikekhrid120_db_user
   ├─ Password: fon£1HMrwAUUcyyu
   └─ Click "Add User"

4. If credentials don't match, reset the password:
   ├─ Click the "..." menu next to the user
   ├─ Select "Edit Password"
   ├─ Copy the new password
   └─ Update .env with the new password (URL-encoded: £ = %C2%A3)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔗 STEP 3: Verify Connection String
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Your current connection string (in .env):

MONGO_URI = mongodb+srv://mohamedalikekhrid120_db_user:fon%C2%A31HMrwAUUcyyu@tradingbook.daxwp5k.mongodb.net/?retryWrites=true&w=majority
MONGO_DBNAME = book_trading

To get the official string directly from Atlas:
1. Go to: Deployment → Clusters → Connect
2. Choose "Drivers"
3. Language: Python, Version: 3.6+
4. Copy the connection string
5. Replace USERNAME and PASSWORD with your actual credentials
6. Update .env if needed

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ STEP 4: Test the Connection
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

After fixing IP whitelist and verifying credentials, run:

   cd Backend
   python test_mongo_connection.py

Expected output:
   ✓ All tests passed! MongoDB connection is working.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 STEP 5: Start the Flask App
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Once the connection test passes:

   python app.py

The app will:
   ✓ Connect to MongoDB Atlas
   ✓ Create necessary indexes
   ✓ Initialize the database
   ✓ Start listening at http://localhost:5000

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 Environment Variables (set in PowerShell):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

$env:MONGO_URI = "mongodb+srv://mohamedalikekhrid120_db_user:fon%C2%A31HMrwAUUcyyu@tradingbook.daxwp5k.mongodb.net/?retryWrites=true&w=majority"
$env:MONGO_DBNAME = "book_trading"

These are already set in: Backend/.env

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❓ TROUBLESHOOTING:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Error: "bad auth : Authentication failed"
→ Check IP whitelist and credentials

Error: "Connection refused"
→ Verify MongoDB is running (should be automatic with Atlas)

Error: "Timeout"
→ Check internet connection and IP whitelist

Need more help?
→ Run: python diagnose_mongo.py (for detailed diagnostics)
→ Check MongoDB Atlas Security settings

╔════════════════════════════════════════════════════════════════════════╗
║                        Next Action Required                             ║
║  1. Fix IP Whitelist in MongoDB Atlas                                   ║
║  2. Verify credentials in Database Access                              ║
║  3. Run: python test_mongo_connection.py                               ║
║  4. Then run: python app.py                                            ║
╚════════════════════════════════════════════════════════════════════════╝
""")
