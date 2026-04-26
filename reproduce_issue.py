import requests
import json

BASE_URL = 'http://localhost:5000/api'

def register(name, email, password):
    response = requests.post(f'{BASE_URL}/auth/register', json={
        'name': name,
        'email': email,
        'password': password
    })
    return response.json()

def login(email, password):
    response = requests.post(f'{BASE_URL}/auth/login', json={
        'email': email,
        'password': password
    })
    return response.json()

def create_trade(token, to_user_id, book_title):
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.post(f'{BASE_URL}/trades', json={
        'to_user_id': to_user_id,
        'book_title': book_title
    }, headers=headers)
    return response.json()

def get_my_trades(token):
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.get(f'{BASE_URL}/trades/my-trades', headers=headers)
    return response.json()

def main():
    # 1. Register User A (Recipient)
    print("Registering User A...")
    user_a = register('User A', 'usera@example.com', 'password123')
    if 'user_id' not in user_a:
        # Try login if already exists
        print("User A might already exist, logging in...")
        login_a = login('usera@example.com', 'password123')
        token_a = login_a['token']
        user_id_a = login_a['user_id']
    else:
        user_id_a = user_a['user_id']
        # Login to get token
        login_a = login('usera@example.com', 'password123')
        token_a = login_a['token']
    
    print(f"User A ID: {user_id_a}")

    # 2. Register User B (Sender)
    print("Registering User B...")
    user_b = register('User B', 'userb@example.com', 'password123')
    if 'user_id' not in user_b:
        print("User B might already exist, logging in...")
        login_b = login('userb@example.com', 'password123')
        token_b = login_b['token']
        user_id_b = login_b['user_id']
    else:
        user_id_b = user_b['user_id']
        # Login to get token
        login_b = login('userb@example.com', 'password123')
        token_b = login_b['token']

    print(f"User B ID: {user_id_b}")

    # 3. User B sends trade to User A
    print("User B sending trade to User A...")
    trade = create_trade(token_b, user_id_a, "Harry Potter")
    print(f"Trade Response: {trade}")

    # 4. User A checks incoming trades
    print("User A checking incoming trades...")
    incoming_trades = get_my_trades(token_a)
    print(f"Incoming Trades for User A: {json.dumps(incoming_trades, indent=2)}")

    # Check if the trade is in the list
    trades = incoming_trades.get('data', [])
    found = False
    for t in trades:
        if t['book_title'] == "Harry Potter" and t['from_user_id'] == user_id_b and t['to_user_id'] == user_id_a:
            found = True
            break
    
    if found:
        print("SUCCESS: Trade found in incoming trades.")
    else:
        print("FAILURE: Trade NOT found in incoming trades.")

if __name__ == '__main__':
    main()
