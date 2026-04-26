#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from nosql_db import get_db
from bson import ObjectId

db = get_db()

# Check trades with all fields
print("=== TRADES WITH ALL FIELDS ===")
trades = list(db['trades'].find({}))
for i, trade in enumerate(trades):
    print(f"\nTrade {i+1}:")
    for key, value in trade.items():
        print(f"  {key}: {value}")
