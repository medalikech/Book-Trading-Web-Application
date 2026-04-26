from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import os

# Load environment from `.env` (PowerShell-style) before importing Database
try:
    # Prefer python-dotenv if available
    from dotenv import load_dotenv
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
except Exception:
    # Manual parse for PowerShell-style .env lines like:
    # $env:MONGO_URI = "mongodb+srv://user:pass@cluster..."
    try:
        env_path = os.path.join(os.path.dirname(__file__), '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    if 'MONGO_URI' in line and '=' in line and not os.environ.get('MONGO_URI'):
                        parts = line.split('=', 1)[1].strip()
                        if parts.startswith('"') or parts.startswith("'"):
                            os.environ['MONGO_URI'] = parts.strip().strip('"').strip("'")
                        else:
                            os.environ['MONGO_URI'] = parts
                    if 'MONGO_DBNAME' in line and '=' in line and not os.environ.get('MONGO_DBNAME'):
                        parts = line.split('=', 1)[1].strip()
                        if parts.startswith('"') or parts.startswith("'"):
                            os.environ['MONGO_DBNAME'] = parts.strip().strip('"').strip("'")
                        else:
                            os.environ['MONGO_DBNAME'] = parts
    except Exception:
        pass
from datetime import datetime, timedelta
from functools import wraps
from db import Database
from nosql_db import get_collection
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['JWT_ALGORITHM'] = 'HS256'
app.config['JWT_EXPIRATION_HOURS'] = 24

# FIX: Configure CORS properly
CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}}, supports_credentials=True)

# Initialize database
# (Connection details are read from MONGO_URI and MONGO_DBNAME environment variables)
db = Database()

@app.before_request
def connect_db():
    """Ensure database connection before each request"""
    # MongoDB client maintains connection pool; no need to reconnect per-request
    db.connect()

@app.teardown_appcontext
def teardown_db(error):
    """Cleanup after request (keep connection alive for pool reuse)"""
    # Don't close the connection; let MongoDB client manage the pool
    pass

# JWT Authentication
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # Skip token check for OPTIONS requests (CORS preflight)
        if request.method == 'OPTIONS':
            return '', 204
        
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Invalid token format'}), 401

        if not token:
            return jsonify({'message': 'Token is missing'}), 401

        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=[app.config['JWT_ALGORITHM']])
            current_user_id = data['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token'}), 401

        # Pass current_user_id as first argument to the wrapped function
        return f(current_user_id, *args, **kwargs)
    return decorated

def generate_token(user_id):
    """Generate JWT token"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=app.config['JWT_EXPIRATION_HOURS'])
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm=app.config['JWT_ALGORITHM'])

def admin_required(f):
    """Decorator to check if user is admin"""
    @wraps(f)
    def decorated(current_user_id, *args, **kwargs):
        user = db.fetch_one('SELECT is_admin FROM users WHERE id = %s', (current_user_id,))
        if not user or not user.get('is_admin'):
            return jsonify({'message': 'Admin access required'}), 403
        return f(current_user_id, *args, **kwargs)
    return decorated

# ===== HEALTH CHECK =====

@app.route('/api/health', methods=['GET', 'OPTIONS'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Backend is running'}), 200

# ===== AUTH ROUTES =====

@app.route('/api/auth/register', methods=['POST', 'OPTIONS'])
def register():
    """Register a new user"""
    if request.method == 'OPTIONS':
        return '', 204
    
    data = request.get_json()

    if not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing required fields'}), 400

    # Check if user exists
    existing_user = db.fetch_one('SELECT id FROM users WHERE email = %s', (data['email'],))
    if existing_user:
        return jsonify({'message': 'User already exists'}), 409

    # Hash password
    hashed_password = generate_password_hash(data['password'])

    # Insert user
    user_id = db.insert('users', {
        'name': data['name'],
        'email': data['email'],
        'password': hashed_password
    })

    if user_id:
        return jsonify({
            'message': 'User registered successfully',
            'user_id': user_id
        }), 201
    else:
        return jsonify({'message': 'Error registering user'}), 500

@app.route('/api/users', methods=['POST'])
def create_user():
    """Create a new user (same as register)"""
    data = request.get_json()

    if not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Name, email, and password are required'}), 400

    # Validate email format
    if '@' not in data['email'] or '.' not in data['email']:
        return jsonify({'message': 'Invalid email format'}), 400

    # Check if user already exists
    existing_user = db.fetch_one('SELECT id FROM users WHERE email = %s', (data['email'],))
    if existing_user:
        return jsonify({'message': 'Email already registered'}), 409

    # Validate password strength
    if len(data['password']) < 6:
        return jsonify({'message': 'Password must be at least 6 characters'}), 400

    # Hash password
    hashed_password = generate_password_hash(data['password'])

    # Insert user
    user_id = db.insert('users', {
        'name': data['name'],
        'email': data['email'],
        'password': hashed_password,
        'is_admin': False
    })

    if user_id:
        return jsonify({
            'message': 'User created successfully',
            'user_id': user_id,
            'name': data['name'],
            'email': data['email']
        }), 201
    else:
        return jsonify({'message': 'Error creating user'}), 500

@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def login():
    """Login user"""
    if request.method == 'OPTIONS':
        return '', 204
    
    data = request.get_json()

    if not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing email or password'}), 400

    user = db.fetch_one('SELECT id, password, is_admin FROM users WHERE email = %s', (data['email'],))

    if not user or not check_password_hash(user['password'], data['password']):
        return jsonify({'message': 'Invalid email or password'}), 401

    token = generate_token(user['id'])
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user_id': user['id'],
        'is_admin': user.get('is_admin', False)
    }), 200

# ===== POSTS ROUTES =====

@app.route('/api/posts', methods=['GET'])
def get_posts():
    """Get all posts with book details"""
    posts = db.fetch_all('''
        SELECT p.*, u.name as user_name FROM posts p
        LEFT JOIN users u ON p.user_id = u.id
        ORDER BY p.created_at DESC
    ''')
    
    return jsonify(posts or []), 200

@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Get single post with all book details"""
    post = db.fetch_one('''
        SELECT p.*, u.name as user_name FROM posts p
        LEFT JOIN users u ON p.user_id = u.id
        WHERE p.id = %s
    ''', (post_id,))
    if not post:
        return jsonify({'message': 'Post not found'}), 404
    
    return jsonify({'data': post}), 200

@app.route('/api/posts', methods=['POST'])
@token_required
def create_post(current_user_id):
    """Create a new post"""
    try:
        data = request.get_json()

        if not data.get('title') or not data.get('description'):
            return jsonify({'message': 'Missing title or description'}), 400

        post_data = {
            'user_id': current_user_id,
            'title': data['title'],
            'description': data['description'],
            'author': data.get('author'),
            'genre': data.get('genre'),
            'condition': data.get('condition'),
            'publication_year': data.get('publication_year'),
            'isbn': data.get('isbn'),
            'language': data.get('language', 'English'),
            'image_url': data.get('image_url', '')
        }
        
        post_id = db.insert('posts', post_data)

        if post_id:
            # Fetch the created post with user info to return full details
            post = db.fetch_one('SELECT * FROM posts WHERE id = %s', (post_id,))
            user = db.fetch_one('SELECT name FROM users WHERE id = %s', (current_user_id,))
            if post:
                post['user_name'] = user.get('name') if user else 'Unknown'
            
            return jsonify({
                'message': 'Post created successfully',
                'post_id': post_id,
                'data': post
            }), 201
        else:
            print(f"[create_post] db.insert returned None for user {current_user_id}")
            return jsonify({'message': 'Error creating post - database insert failed'}), 500
    except Exception as e:
        print(f"[create_post] Exception: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'message': 'Error creating post', 'error': str(e)}), 500

@app.route('/api/posts/<int:post_id>', methods=['PUT'])
@token_required
def update_post(current_user_id, post_id):
    """Update a post"""
    post = db.fetch_one('SELECT user_id FROM posts WHERE id = %s', (post_id,))

    if not post:
        return jsonify({'message': 'Post not found'}), 404

    if post['user_id'] != current_user_id:
        return jsonify({'message': 'Unauthorized'}), 403

    data = request.get_json()
    result = db.update('posts', data, f'id = {post_id}')

    if result:
        return jsonify({'message': 'Post updated successfully'}), 200
    else:
        return jsonify({'message': 'Error updating post'}), 500

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
@token_required
def delete_post(current_user_id, post_id):
    """Delete a post"""
    post = db.fetch_one('SELECT user_id FROM posts WHERE id = %s', (post_id,))

    if not post:
        return jsonify({'message': 'Post not found'}), 404

    # Allow deletion if requester is the owner or an admin
    if post['user_id'] != current_user_id:
        user = db.fetch_one('SELECT is_admin FROM users WHERE id = %s', (current_user_id,))
        if not user or not user.get('is_admin'):
            return jsonify({'message': 'Unauthorized'}), 403

    result = db.delete('posts', f'id = {post_id}')

    if result:
        return jsonify({'message': 'Post deleted successfully'}), 200
    else:
        return jsonify({'message': 'Error deleting post'}), 500

# ===== TRADES ROUTES =====

@app.route('/api/trades', methods=['GET'])
@token_required
def get_trades(current_user_id):
    """Get all trades"""
    trades = db.fetch_all('SELECT * FROM trades ORDER BY created_at DESC')
    return jsonify({'data': trades or []}), 200

@app.route('/api/trades/my-trades', methods=['GET'])
@token_required
def get_my_trades(current_user_id):
    """Get user's trade requests"""
    trades = db.fetch_all(
        'SELECT * FROM trades WHERE to_user_id = %s ORDER BY created_at DESC',
        (current_user_id,)
    )
    return jsonify({'data': trades or []}), 200

@app.route('/api/trades/sent', methods=['GET'])
@token_required
def get_sent_trades(current_user_id):
    """Get trades sent by current user"""
    trades = db.fetch_all(
        'SELECT * FROM trades WHERE from_user_id = %s ORDER BY created_at DESC',
        (current_user_id,)
    )
    return jsonify({'data': trades or []}), 200

@app.route('/api/trades', methods=['POST'])
@token_required
def create_trade(current_user_id):
    """Create a trade request"""
    data = request.get_json()

    if not data.get('to_user_id') or not data.get('book_title') or not data.get('offered_book_title'):
        return jsonify({'message': 'Missing required fields'}), 400

    # Prevent trading with oneself
    if int(data.get('to_user_id')) == current_user_id:
        return jsonify({'message': 'You cannot trade with yourself'}), 400

    trade_id = db.insert('trades', {
        'from_user_id': current_user_id,
        'to_user_id': data['to_user_id'],
        'book_title': data['book_title'],
        'offered_book_title': data['offered_book_title'],
        'status': 'pending'
    })

    if trade_id:
        return jsonify({
            'message': 'Trade request created',
            'trade_id': trade_id
        }), 201
    else:
        return jsonify({'message': 'Error creating trade'}), 500

@app.route('/api/trades/<int:trade_id>/accept', methods=['POST'])
@token_required
def accept_trade(current_user_id, trade_id):
    """Accept a trade request and transfer both books"""
    try:
        trade = db.fetch_one('SELECT * FROM trades WHERE id = %s', (trade_id,))

        if not trade:
            return jsonify({'message': 'Trade not found'}), 404

        if trade['to_user_id'] != current_user_id:
            return jsonify({'message': 'Unauthorized'}), 403

        # Find the requested book (owned by current user)
        requested_book = db.fetch_one(
            'SELECT id FROM posts WHERE title = %s AND user_id = %s',
            (trade['book_title'], trade['to_user_id'])
        )

        if not requested_book:
            return jsonify({'message': f'Requested book not found: {trade["book_title"]}'}), 404

        # Find the offered book (owned by requester)
        offered_book = db.fetch_one(
            'SELECT id FROM posts WHERE title = %s AND user_id = %s',
            (trade['offered_book_title'], trade['from_user_id'])
        )

        if not offered_book:
            return jsonify({'message': f'Offered book not found: {trade["offered_book_title"]}'}), 404

        # Update trade status to accepted
        trade_result = db.update('trades', {'status': 'accepted'}, f'id = {trade_id}')
        
        if not trade_result:
            print(f"[accept_trade] Failed to update trade {trade_id} status")
            return jsonify({'message': 'Error accepting trade'}), 500

        # Transfer requested book to requester (from_user)
        transfer1 = db.update(
            'posts', 
            {'user_id': trade['from_user_id']}, 
            f'id = {requested_book["id"]}'
        )

        if not transfer1:
            print(f"[accept_trade] Failed to transfer requested book (post id {requested_book['id']})")

        # Transfer offered book to current user (to_user)
        transfer2 = db.update(
            'posts', 
            {'user_id': trade['to_user_id']}, 
            f'id = {offered_book["id"]}'
        )

        if not transfer2:
            print(f"[accept_trade] Failed to transfer offered book (post id {offered_book['id']})")

        if not transfer1 or not transfer2:
            # Rollback if either transfer fails
            db.update('trades', {'status': 'pending'}, f'id = {trade_id}')
            if transfer1:  # Rollback first transfer if it succeeded
                db.update('posts', {'user_id': trade['to_user_id']}, f'id = {requested_book["id"]}')
            return jsonify({'message': 'Error transferring books'}), 500

        return jsonify({
            'message': 'Trade accepted and both books transferred',
            'transfers': {
                'requested_book': trade['book_title'],
                'new_owner': trade['from_user_id'],
                'offered_book': trade['offered_book_title'],
                'received_by': trade['to_user_id']
            }
        }), 200
    except Exception as e:
        print(f"[accept_trade] Exception: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'message': 'Error accepting trade', 'error': str(e)}), 500

@app.route('/api/trades/<int:trade_id>/refuse', methods=['POST'])
@token_required
def refuse_trade(current_user_id, trade_id):
    """Refuse a trade request"""
    trade = db.fetch_one('SELECT * FROM trades WHERE id = %s', (trade_id,))

    if not trade:
        return jsonify({'message': 'Trade not found'}), 404

    if trade['to_user_id'] != current_user_id:
        return jsonify({'message': 'Unauthorized'}), 403

    result = db.update('trades', {'status': 'refused'}, f'id = {trade_id}')

    if result:
        return jsonify({'message': 'Trade refused'}), 200
    else:
        return jsonify({'message': 'Error refusing trade'}), 500

# ===== RATINGS ROUTES =====

@app.route('/api/ratings', methods=['POST'])
@token_required
def submit_rating(current_user_id):
    """Submit a rating for a user"""
    data = request.get_json()

    if not data.get('user_id') or not data.get('stars'):
        return jsonify({'message': 'Missing required fields'}), 400

    if not (1 <= int(data['stars']) <= 5):
        return jsonify({'message': 'Stars must be between 1 and 5'}), 400

    rating_id = db.insert('ratings', {
        'user_id': data['user_id'],
        'rated_by_user_id': current_user_id,
        'stars': data['stars'],
        'review': data.get('review', '')
    })

    if rating_id:
        return jsonify({
            'message': 'Rating submitted',
            'rating_id': rating_id
        }), 201
    else:
        return jsonify({'message': 'Error submitting rating'}), 500

@app.route('/api/ratings/user/<int:user_id>', methods=['GET'])
def get_user_rating(user_id):
    """Get user's average rating"""
    result = db.fetch_one(
        'SELECT AVG(stars) as average_rating FROM ratings WHERE user_id = %s',
        (user_id,)
    )
    return jsonify({'data': result}), 200


@app.route('/api/ratings/post', methods=['POST'])
@token_required
def submit_post_rating(current_user_id):
    """Submit a rating for a post (only current owner may rate their post)"""
    data = request.get_json() or {}
    post_id = data.get('post_id')
    stars = data.get('stars')

    if post_id is None or stars is None:
        return jsonify({'message': 'Missing required fields'}), 400

    try:
        stars = int(stars)
    except Exception:
        return jsonify({'message': 'Invalid stars value'}), 400

    if not (1 <= stars <= 5):
        return jsonify({'message': 'Stars must be between 1 and 5'}), 400

    post = db.fetch_one('SELECT * FROM posts WHERE id = %s', (post_id,))
    if not post:
        return jsonify({'message': 'Post not found'}), 404

    # Only current owner can rate the book they currently have
    if post.get('user_id') != current_user_id:
        return jsonify({'message': 'Only the current owner may rate this book'}), 403

    rating_id = db.insert('ratings', {
        'post_id': post_id,
        'rated_by_user_id': current_user_id,
        'stars': stars,
        'review': data.get('review', '')
    })

    if rating_id:
        return jsonify({'message': 'Post rating submitted', 'rating_id': rating_id}), 201
    else:
        return jsonify({'message': 'Error submitting post rating'}), 500


@app.route('/api/ratings/post/<int:post_id>', methods=['GET'])
def get_post_owner_rating(post_id):
    """Return the latest rating submitted by the current owner of the post (if any)."""
    post = db.fetch_one('SELECT * FROM posts WHERE id = %s', (post_id,))
    if not post:
        return jsonify({'message': 'Post not found'}), 404

    owner_id = post.get('user_id')
    ratings_coll = get_collection('ratings')
    # Find latest rating for this post by its current owner
    doc = ratings_coll.find_one(
        {'post_id': post_id, 'rated_by_user_id': owner_id},
        sort=[('created_at', -1)]
    )

    if not doc:
        return jsonify({'data': None}), 200

    res = {
        'id': doc.get('id') or None,
        'post_id': doc.get('post_id'),
        'rated_by_user_id': doc.get('rated_by_user_id'),
        'stars': doc.get('stars'),
        'review': doc.get('review', ''),
        'created_at': doc.get('created_at').isoformat() if doc.get('created_at') else None
    }
    return jsonify({'data': res}), 200

# ===== USERS ROUTES =====

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get user details"""
    user = db.fetch_one('SELECT id, name, email, created_at FROM users WHERE id = %s', (user_id,))
    if not user:
        return jsonify({'message': 'User not found'}), 404
    return jsonify({'data': user}), 200

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@token_required
def update_user(current_user_id, user_id):
    """Update user profile"""
    # Only allow users to update their own profile
    if current_user_id != user_id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    if not data.get('name') or not data.get('email'):
        return jsonify({'message': 'Name and email are required'}), 400
    
    update_data = {
        'name': data['name'],
        'email': data['email']
    }
    
    # Only update password if provided
    if data.get('password'):
        if len(data['password']) < 6:
            return jsonify({'message': 'Password must be at least 6 characters'}), 400
        update_data['password'] = generate_password_hash(data['password'])
    
    result = db.update('users', update_data, f'id = {user_id}')
    
    if result:
        return jsonify({'message': 'Profile updated successfully'}), 200
    else:
        return jsonify({'message': 'Error updating profile'}), 500

# ===== ADMIN ROUTES =====

@app.route('/api/admin/users', methods=['GET'])
@token_required
def get_all_users(current_user_id):
    """Get all users (admin only)"""
    # Check if user is admin
    user = db.fetch_one('SELECT is_admin FROM users WHERE id = %s', (current_user_id,))
    if not user or not user.get('is_admin'):
        return jsonify({'message': 'Admin access required'}), 403
    
    users = db.fetch_all('SELECT id, name, email, is_admin, created_at FROM users ORDER BY created_at DESC')
    return jsonify({'data': users or []}), 200

@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@token_required
def delete_user_admin(current_user_id, user_id):
    """Delete a user (admin only)"""
    # Check if user is admin
    user = db.fetch_one('SELECT is_admin FROM users WHERE id = %s', (current_user_id,))
    if not user or not user.get('is_admin'):
        return jsonify({'message': 'Admin access required'}), 403
    
    # Prevent admin from deleting themselves
    if current_user_id == user_id:
        return jsonify({'message': 'Cannot delete your own admin account'}), 400
    
    # Check if user exists
    target_user = db.fetch_one('SELECT id FROM users WHERE id = %s', (user_id,))
    if not target_user:
        return jsonify({'message': 'User not found'}), 404
    
    # Delete user (this will also cascade delete their posts and trades if foreign keys are set)
    result = db.delete('users', f'id = {user_id}')
    
    if result:
        return jsonify({'message': 'User deleted successfully'}), 200
    else:
        return jsonify({'message': 'Error deleting user'}), 500

# ===== ERROR HANDLERS =====

@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    import traceback
    print(f"500 Error: {error}")
    traceback.print_exc()
    return jsonify({'message': 'Internal server error', 'error': str(error)}), 500

@app.errorhandler(Exception)
def handle_exception(error):
    import traceback
    print(f"Unhandled Exception: {error}")
    traceback.print_exc()
    return jsonify({'message': 'Internal server error', 'error': str(error)}), 500

# ===== INITIALIZATION =====

if __name__ == '__main__':
    # Create tables on startup
    if db.connect():
        try:
            db.create_tables()
            print("Database initialized successfully")
        except Exception as e:
            print(f"Warning: Could not initialize database indexes: {e}")
            print("  The app will continue running. Data operations may fail until MongoDB is available.")
    else:
        print("Warning: Could not connect to MongoDB.")
        print("  Make sure MongoDB is running at: mongodb://localhost:27017")
        print("  Or set MONGO_URI environment variable for a different server.")
        print("  The server will start anyway; endpoints will fail until MongoDB is available.")
    
    print("\n" + "="*60)
    print("Flask server starting at http://localhost:5000")
    print("Frontend (if running) should access the API at http://localhost:5000/api/*")
    print("="*60 + "\n")
    
    # Run the app
    app.run(debug=False, host='localhost', port=5000)
