import os
from typing import Optional
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import ssl

# Configuration via environment variables:
# - MONGO_URI: MongoDB connection string
#   Examples:
#     - Local: mongodb://localhost:27017
#     - Atlas: mongodb+srv://user:pass@cluster.mongodb.net/?retryWrites=true&w=majority
# - MONGO_DBNAME: database name to use (default: book_trading)

_client = None
_db = None

def init_db(uri: Optional[str] = None, dbname: Optional[str] = None, timeout_ms: int = 5000):
    """Initialize a global MongoDB client and database handle.

    Call this once at application startup (e.g. from `app.py`).
    
    Environment variables:
      MONGO_URI: Full connection string (overrides default)
      MONGO_DBNAME: Database name (default: book_trading)
    """
    global _client, _db
    if _client is not None:
        return _db

    uri = uri or os.environ.get("MONGO_URI")
    dbname = dbname or os.environ.get("MONGO_DBNAME")

    # If environment variables are not set, attempt to read a local `.env` file
    # The repo `.env` may be a PowerShell snippet like:
    #   $env:MONGO_URI = "mongodb+srv://..."
    #   $env:MONGO_DBNAME = "book_trading"
    if not uri or not dbname:
        try:
            env_path = os.path.join(os.path.dirname(__file__), '.env')
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith('#'):
                            continue
                        # Support PowerShell style: $env:MONGO_URI = "..."
                        if 'MONGO_URI' in line and '=' in line and not uri:
                            # extract value between quotes or after =
                            parts = line.split('=', 1)[1].strip()
                            if parts.startswith('"') or parts.startswith("'"):
                                uri = parts.strip().strip('"').strip("'")
                            else:
                                uri = parts
                        if 'MONGO_DBNAME' in line and '=' in line and not dbname:
                            parts = line.split('=', 1)[1].strip()
                            if parts.startswith('"') or parts.startswith("'"):
                                dbname = parts.strip().strip('"').strip("'")
                            else:
                                dbname = parts
        except Exception:
            # If parsing fails, fall back to defaults below
            pass

    uri = uri or "mongodb://localhost:27017"
    dbname = dbname or "book_trading"

    # For MongoDB Atlas, we need to handle SSL properly
    # Create SSL context to bypass certificate issues if needed
    print(f"[nosql_db] Attempting MongoDB connection using URI: {uri}")
    try:
        ssl_context = ssl.create_default_context()
        client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms, ssl_context=ssl_context)
    except Exception:
        # If SSL context fails, try with tlsAllowInvalidCertificates for development
        # This is NOT recommended for production
        try:
            if 'mongodb+srv' in uri:
                # Add tlsAllowInvalidCertificates parameter for Atlas connections unless already present
                if 'tlsallowinvalidcertificates' not in uri.lower():
                    uri_with_params = uri + ("&" if "?" in uri else "?") + "tlsAllowInvalidCertificates=true"
                    print(f"[nosql_db] Fallback: creating MongoClient with uri: {uri_with_params}")
                    client = MongoClient(uri_with_params, serverSelectionTimeoutMS=timeout_ms)
                else:
                    print(f"[nosql_db] Fallback: using provided uri (tlsAllowInvalidCertificates already present): {uri}")
                    client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)
            else:
                print(f"[nosql_db] Fallback: creating MongoClient with uri: {uri}")
                client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)
        except Exception:
            # Last resort - basic connection
            print(f"[nosql_db] Last-resort: creating basic MongoClient with uri: {uri}")
            client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)
    
    try:
        # Trigger server selection to fail fast if unavailable
        client.server_info()
    except ServerSelectionTimeoutError:
        # Let the caller handle connection issues; keep client for retries
        pass

    _client = client
    _db = client[dbname]
    return _db

def get_db():
    """Return the initialized DB handle; call `init_db` first if needed."""
    global _db
    if _db is None:
        return init_db()
    return _db

def get_collection(name: str):
    """Get a collection by name from the app database."""
    db = get_db()
    return db[name]

def close_db():
    global _client, _db
    if _client is not None:
        _client.close()
    _client = None
    _db = None
