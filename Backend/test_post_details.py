import requests
import json

r = requests.get('http://localhost:5000/api/posts')
print(f"Status: {r.status_code}")
if r.status_code == 200:
    data = r.json()
    print(f"Response type: {type(data)}")
    print(f"Number of posts: {len(data)}")
    if data:
        print("\n=== FIRST POST ===")
        print(json.dumps(data[0], indent=2))
