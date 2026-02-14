# sessions/redis_store.py
import json
import time
import uuid
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime


 
def datetime_serializer(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

# -----------------------
# Configuration
# -----------------------

SESSION_TTL = 1800          # 30 minutes (session expiry)
SESSION_LOCK_TTL = 10       # seconds (short-lived lock)

REDIS_AVAILABLE = True

try:
    redis_client = redis.Redis(
        host="localhost",
        port=6379,
        db=0,
        decode_responses=True,
    )
except Exception:
    REDIS_AVAILABLE = False
    redis_client = None
    print("[WARN] Redis not available, using in-memory store")


class RedisServices:
    """
    Redis-backed session store with:
    - in-memory fallback
    - session lifecycle tracking
    - distributed session locking (multi-agent safe)
    """
 

    def __init__(self, db: AsyncSession):
        self.db = db
        self._in_memory_store: dict[str, dict] = {}

    # =====================================================
    # Session Locking (Multi-agent safety)
    # =====================================================

    async def acquire_session_lock(self, client_id: str) -> str | None:
        """
        Acquire a Redis lock for a session.
        Returns a lock token if successful, otherwise None.
        """
        if not REDIS_AVAILABLE or not redis_client:
            return "in-memory-lock"

        lock_key = f"chat:lock:{client_id}"
        token = str(uuid.uuid4())

        # NX = only set if not exists
        # EX = auto-expire to avoid deadlocks
        acquired = await redis_client.set(
            lock_key,
            token,
            nx=True,
            ex=SESSION_LOCK_TTL,
        )

        return token if acquired else None

    async def release_session_lock(self, client_id: str, token: str):
        """
        Release the lock only if the token matches.
        Prevents deleting someone else’s lock.
        """
        if not REDIS_AVAILABLE or not redis_client:
            return

        lock_key = f"chat:lock:{client_id}"

        lua_script = """
        if redis.call("GET", KEYS[1]) == ARGV[1] then
            return redis.call("DEL", KEYS[1])
        else
            return 0
        end
        """

        await redis_client.eval(lua_script, 1, lock_key, token)

    # =====================================================
    # Save session
    # =====================================================

    async def save_session(self, client_id: str, state: dict):
        """
        Persist session state with timestamps.
        """
        state.setdefault("created_at", time.time())
        state["last_active_at"] = time.time()

        if REDIS_AVAILABLE and redis_client:
            try:
                await redis_client.setex(
                    f"chat:session:{client_id}",
                    SESSION_TTL,
                    json.dumps(state, default=datetime_serializer)
                )
                return
            except Exception as e:
                print(f"[WARN] Redis save failed: {e}")

        # In-memory fallback
        self._in_memory_store[client_id] = state

    # =====================================================
    # Load session
    # =====================================================

    
    async def load_session(self, client_id: str) -> dict | None:
        """Load session state."""
        if REDIS_AVAILABLE and redis_client:
            try:
                raw = await redis_client.get(f"chat:session:{client_id}")
                if raw:
                    data = json.loads(raw)
                    # Convert datetime strings back to datetime objects
                    if "last_intent_at" in data and isinstance(data["last_intent_at"], str):
                        data["last_intent_at"] = datetime.fromisoformat(data["last_intent_at"])
                        
                    if "language" not in data or not data["language"]:
                        data["language"] = "en"
                        
                    if "detected_language" not in data or not data["detected_language"]:
                        data["detected_language"] = "en"
                    return data
                return None
            except Exception as e:
                print(f"[WARN] Redis load failed: {e}")

        return self._in_memory_store.get(client_id)

    # =====================================================
    # Agent lifecycle tracking
    # =====================================================

    async def mark_agent_started(self, client_id: str):
        """
        Mark that an agent is actively handling the session.
        """
        session = await self.load_session(client_id) or {}
        session["agent_active"] = True
        session["agent_finished"] = False
        await self.save_session(client_id, session)

    async def mark_agent_finished(self, client_id: str):
        """
        Mark agent task as completed.
        """
        session = await self.load_session(client_id) or {}
        session["agent_active"] = False
        session["agent_finished"] = True
        session["agent_finished_at"] = time.time()
        await self.save_session(client_id, session)

    async def mark_client_satisfied(self, client_id: str, satisfied: bool = True):
        """
        Store user satisfaction confirmation.
        """
        session = await self.load_session(client_id) or {}
        session["client_satisfied"] = satisfied
        session["client_satisfied_at"] = time.time()
        await self.save_session(client_id, session)

    # =====================================================
    # Clear session
    # =====================================================

    async def clear_session(self, client_id: str):
        """
        Fully remove session.
        """
        if REDIS_AVAILABLE and redis_client:
            try:
                await redis_client.delete(f"chat:session:{client_id}")
                return
            except Exception as e:
                print(f"[WARN] Redis delete failed: {e}")

        self._in_memory_store.pop(client_id, None)


# 🧪 How to use this safely (example)
# lock = await redis_service.acquire_session_lock(client_id)

# if not lock:
#     # Another agent is already handling this session
#     return

# try:
#     await redis_service.mark_agent_started(client_id)

#     # do agent work...

#     await redis_service.mark_agent_finished(client_id)

# finally:
#     await redis_service.release_session_lock(client_id, lock)