"""MongoDB-backed compatibility layer implementing the previous
`Database` interface used by the project. This file provides a minimal
translation layer so the rest of the application can continue calling
`Database().fetch_one(...)`, `insert(...)`, `update(...)`, etc.

This is intentionally lightweight and implements the SQL patterns that
the current codebase uses (simple WHERE clauses on `id`, `email`, and
basic joins). For production use you should refactor the app to use
proper MongoDB queries and models.
"""

from datetime import datetime
import re
from bson.objectid import ObjectId
from pymongo.collection import ReturnDocument
from nosql_db import init_db, get_collection


def _sanitize_doc(doc):
    """Convert MongoDB document to JSON-serializable dict by removing _id and converting ObjectIds."""
    if doc is None:
        return None
    if isinstance(doc, dict):
        # Remove _id field and convert any remaining ObjectIds to strings
        result = {}
        for key, value in doc.items():
            if key == '_id':
                continue  # Skip MongoDB's internal _id
            if isinstance(value, ObjectId):
                result[key] = str(value)
            else:
                result[key] = value
        return result
    return doc


def _sanitize_docs(docs):
    """Convert list of MongoDB documents to JSON-serializable dicts."""
    if docs is None:
        return None
    return [_sanitize_doc(doc) for doc in docs]


class Database:
    def __init__(self, host='localhost', user='root', password='', database='book_trading'):
        # keep signature for compatibility; actual connection handled by nosql_db
        self.db = None

    def _ensure_db(self):
        if self.db is None:
            self.db = init_db()
        return self.db

    def connect(self):
        try:
            self._ensure_db()
            return True
        except Exception:
            return False

    def disconnect(self):
        # Don't close the connection; let MongoDB client manage the connection pool
        # Closing after every request would kill the connection pool efficiency
        pass

    # --- helper utilities ---
    def _next_id(self, name: str) -> int:
        try:
            coll = get_collection('counters')
            doc = coll.find_one_and_update(
                {'_id': name},
                {'$inc': {'seq': 1}},
                upsert=True,
                return_document=ReturnDocument.AFTER,
            )
            return int(doc['seq'])
        except Exception as e:
            raise RuntimeError(f"Failed to get next ID for {name}. Is MongoDB running? Error: {e}")

    def _parse_id_from_condition(self, condition: str):
        if not condition:
            return None
        m = re.search(r'id\s*=\s*(\d+)', condition)
        if m:
            return int(m.group(1))
        return None

    # --- CRUD methods ---
    def insert(self, table, data):
        try:
            coll = get_collection(table)
            # emulate auto-increment integer id for key collections
            if table in ('users', 'posts', 'trades', 'ratings'):
                data = dict(data)
                data.setdefault('created_at', datetime.utcnow())
                try:
                    data['id'] = self._next_id(table)
                except Exception as id_err:
                    print(f"[db.insert] Failed to get next ID for {table}: {id_err}")
                    raise
                try:
                    coll.insert_one(data)
                    print(f"[db.insert] Successfully inserted {table} with id={data['id']}")
                    return data['id']
                except Exception as insert_err:
                    print(f"[db.insert] Failed to insert into {table}: {insert_err}")
                    raise
            else:
                res = coll.insert_one(data)
                return str(res.inserted_id)
        except Exception as e:
            print(f"[db.insert] Error inserting into {table}: {e}")
            import traceback
            traceback.print_exc()
            return None

    def fetch_one(self, query, params=None):
        # Handle common patterns used in the app
        q = query.lower()
        params = params or ()

        # SELECT name FROM users WHERE id = %s
        if 'from users' in q and 'where id' in q and params:
            users = get_collection('users')
            user = users.find_one({'id': params[0]})
            return _sanitize_doc(user)

        # SELECT id FROM users WHERE email = %s
        if 'from users' in q and 'where email' in q and params:
            users = get_collection('users')
            return _sanitize_doc(users.find_one({'email': params[0]}))

        # SELECT ... FROM <table> WHERE title = %s AND user_id = %s
        if 'where title' in q and 'and user_id' in q and len(params) >= 2:
            table_m = re.search(r'from\s+(\w+)', q)
            if table_m:
                table = table_m.group(1)
                coll = get_collection(table)
                return _sanitize_doc(coll.find_one({'title': params[0], 'user_id': params[1]}))

        # WHERE id = %s or WHERE id = <num>
        if 'where id' in q and params:
            # assume params[0] is the id
            # try to find table name
            m = re.search(r'from\s+(\w+)', q)
            if m:
                table = m.group(1)
                coll = get_collection(table)
                return _sanitize_doc(coll.find_one({'id': params[0]}))

        # Generic fallback: try to extract id from query string
        m = re.search(r'where\s+id\s*=\s*(\d+)', q)
        if m:
            table_m = re.search(r'from\s+(\w+)', q)
            if table_m:
                table = table_m.group(1)
                coll = get_collection(table)
                return _sanitize_doc(coll.find_one({'id': int(m.group(1))}))

        # SELECT * FROM <table> WHERE id = %s
        if 'select *' in q and 'where id' in q and params:
            table_m = re.search(r'from\s+(\w+)', q)
            if table_m:
                table = table_m.group(1)
                coll = get_collection(table)
                return _sanitize_doc(coll.find_one({'id': params[0]}))

        # Specific join used for posts with user name (single post)
        if 'select p.*, u.name as user_name from posts p' in q and 'where p.id' in q and params:
            posts = get_collection('posts')
            users = get_collection('users')
            post = posts.find_one({'id': params[0]})
            if post is not None:
                user = users.find_one({'id': post.get('user_id')})
                post['user_name'] = user.get('name') if user else None
            return _sanitize_doc(post)

        # Specific join for posts with user name (when using p.id in WHERE without explicit LEFT JOIN syntax)
        if 'select p.*' in q and 'from posts p' in q and 'left join users' in q:
            posts = get_collection('posts')
            users = get_collection('users')
            # Extract post id from WHERE clause
            id_m = re.search(r'where\s+p\.id\s*=\s*%s', q)
            if id_m and params:
                post = posts.find_one({'id': params[0]})
                if post is not None:
                    user = users.find_one({'id': post.get('user_id')})
                    post['user_name'] = user.get('name') if user else None
                return _sanitize_doc(post)

        # Default: return None
        return None

    def fetch_all(self, query, params=None):
        q = query.lower()
        params = params or ()

        # Users list
        if 'select id, name, email, is_admin from users' in q or 'from users' in q and 'select' in q:
            users = get_collection('users')
            projection = {'_id': False}
            docs = list(users.find({}, projection))
            return _sanitize_docs(docs)

        # Posts with user_name join
        if 'select p.*, u.name as user_name from posts p' in q:
            posts = get_collection('posts')
            users = get_collection('users')
            docs = []
            for post in posts.find().sort('created_at', -1):
                user = users.find_one({'id': post.get('user_id')})
                post['user_name'] = user.get('name') if user else None
                docs.append(post)
            return _sanitize_docs(docs)

        # Trades queries
        if 'from trades' in q:
            trades = get_collection('trades')
            if 'where to_user_id = %s' in q and params:
                return _sanitize_docs(list(trades.find({'to_user_id': params[0]}).sort('created_at', -1)))
            if 'where from_user_id = %s' in q and params:
                return _sanitize_docs(list(trades.find({'from_user_id': params[0]}).sort('created_at', -1)))
            return _sanitize_docs(list(trades.find().sort('created_at', -1)))

        # Ratings average
        if 'select avg(stars) as average_rating from ratings where user_id = %s' in q and params:
            ratings = get_collection('ratings')
            pipeline = [
                {'$match': {'user_id': params[0]}},
                {'$group': {'_id': '$user_id', 'average_rating': {'$avg': '$stars'}}}
            ]
            res = list(ratings.aggregate(pipeline))
            return _sanitize_doc(res[0]) if res else {'average_rating': None}

        # Fallback: return empty list
        return []

    def update(self, table, data, condition):
        coll = get_collection(table)
        id_val = self._parse_id_from_condition(condition)
        if id_val is None:
            return None
        res = coll.update_one({'id': id_val}, {'$set': data})
        return res.modified_count

    def delete(self, table, condition):
        coll = get_collection(table)
        id_val = self._parse_id_from_condition(condition)
        if id_val is None:
            return None
        res = coll.delete_one({'id': id_val})
        return res.deleted_count

    def execute_query(self, query, params=None, commit=True):
        # Not implemented for MongoDB compatibility shim
        raise NotImplementedError('Direct SQL execution is not supported in MongoDB mode')

    def create_tables(self):
        # Create useful indexes and ensure counters exist
        try:
            users = get_collection('users')
            users.create_index('email', unique=True)
            posts = get_collection('posts')
            posts.create_index('id', unique=True)
            trades = get_collection('trades')
            trades.create_index('id', unique=True)
            ratings = get_collection('ratings')
            ratings.create_index('id', unique=True)
            counters = get_collection('counters')
            # ensure counters start at 0 if missing
            for name in ('users', 'posts', 'trades', 'ratings'):
                counters.update_one({'_id': name}, {'$setOnInsert': {'seq': 0}}, upsert=True)
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to initialize database: {e}")

    def test_pool(self):
        return True