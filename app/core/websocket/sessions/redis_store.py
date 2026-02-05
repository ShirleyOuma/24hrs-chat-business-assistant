# sessions/redis_store.py
import json
import time

# Try importing redis
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

# -----------------------
# Configuration
# -----------------------
SESSION_TTL = 1800  # 30 minutes

# In-memory fallback store
_in_memory_store = {}

if REDIS_AVAILABLE:
    try:
        redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
        # Test connection
        redis_client.ping()
        print("[INFO] Redis connected")
    except redis.ConnectionError:
        print("[WARN] Redis not available, using in-memory store")
        REDIS_AVAILABLE = False
else:
    print("[WARN] Redis library not installed, using in-memory store")

# -----------------------
# Save session
# -----------------------
def save_session(client_id: str, state: dict):
    state["last_active_at"] = time.time()
    if REDIS_AVAILABLE:
        try:
            redis_client.setex(f"chat:session:{client_id}", SESSION_TTL, json.dumps(state))
        except redis.ConnectionError:
            print("[WARN] Redis save failed, storing in-memory")
            _in_memory_store[client_id] = state
    else:
        _in_memory_store[client_id] = state

# -----------------------
# Load session
# -----------------------
def load_session(client_id: str):
    if REDIS_AVAILABLE:
        try:
            raw = redis_client.get(f"chat:session:{client_id}")
            return json.loads(raw) if raw else None
        except redis.ConnectionError:
            return _in_memory_store.get(client_id)
    else:
        return _in_memory_store.get(client_id)

# -----------------------
# Clear session
# -----------------------
def clear_session(client_id: str):
    if REDIS_AVAILABLE:
        try:
            redis_client.delete(f"chat:session:{client_id}")
        except redis.ConnectionError:
            _in_memory_store.pop(client_id, None)
    else:
        _in_memory_store.pop(client_id, None)
