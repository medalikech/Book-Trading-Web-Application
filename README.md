# Book Trading Application

A full-stack web application built with React and Flask for trading books between users.

## Project Structure

```
Web_Project/
├── Backend/
│   ├── app.py          # Flask application
│   ├── db.py           # Database connection and operations
│   └── requirements.txt # Python dependencies
└── Frontend/
    ├── src/
    │   ├── components/  # React components
    │   ├── api/        # API utilities
    │   └── App.jsx     # Main app component
    ├── api.js          # API configuration
    └── package.json    # Node dependencies
```

## Backend Setup

### Prerequisites
- Python 3.7+
- MySQL Server

### Installation

1. Navigate to the Backend folder:
```bash
cd Backend
```

2. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create MySQL database:
```sql
CREATE DATABASE book_trading;
```

5. Update database credentials in `app.py` if needed:
```python
db = Database(
    host='localhost',
    user='root',
    password='your_password',
    database='book_trading'
)
```

6. Run the Flask app:
```bash
python app.py
```

The backend will be available at `http://localhost:5000`

## Frontend Setup

### Prerequisites
- Node.js and npm

### Installation

1. Navigate to the Frontend folder:
```bash
cd Frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will open at `http://localhost:3000`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user

### Posts
- `GET /api/posts` - Get all posts
- `GET /api/posts/<id>` - Get a single post
- `POST /api/posts` - Create a new post (requires auth)
- `PUT /api/posts/<id>` - Update a post (requires auth)
- `DELETE /api/posts/<id>` - Delete a post (requires auth)

### Trades
- `GET /api/trades` - Get all trades
- `GET /api/trades/my-trades` - Get user's trade requests (requires auth)
- `POST /api/trades` - Create a trade request (requires auth)
- `POST /api/trades/<id>/accept` - Accept a trade (requires auth)

### Ratings
- `POST /api/ratings` - Submit a rating (requires auth)
- `GET /api/ratings/user/<id>` - Get user's average rating

### Users
- `GET /api/users/<id>` - Get user details
- `PUT /api/users/<id>` - Update user details (requires auth)

## Features

- User registration and login with JWT authentication
- Create and browse book posts
- Trade requests between users
- User rating system
- CORS enabled for frontend communication

## Notes

- The database is automatically created on first run
- JWT tokens are valid for 24 hours
- All protected routes require Bearer token in Authorization header
