# sessions/redis_store.py
import json
import time
import uuid
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession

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
                    json.dumps(state),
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
        """
        Load session state.
        """
        if REDIS_AVAILABLE and redis_client:
            try:
                raw = await redis_client.get(f"chat:session:{client_id}")
                return json.loads(raw) if raw else None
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


    # =====================================================
    # Tickets
    # =====================================================
    async def add_agent_to_ticket(self, ticket_id: str, agent_id: str):
        await redis_client.sadd(f"chat:ticket:agents:{ticket_id}", agent_id)

    async def add_client_to_ticket(self, ticket_id: str, client_id: str):
        await redis_client.sadd(f"chat:ticket:clients:{ticket_id}", client_id)

    async def has_client(self, ticket_id: str) -> bool:
        return await redis_client.scard(f"chat:ticket:clients:{ticket_id}") > 0

    async def get_agents(self, ticket_id: str) -> set[str]:
        return await redis_client.smembers(f"chat:ticket:agents:{ticket_id}")
    
    async def acquire_ticket_lock(self, ticket_id: str, agent_id: str) -> bool:
        key = f"ticket:lock:{ticket_id}"
        return await redis.set(key, agent_id, nx=True, ex=300)

    async def release_ticket_lock(self, ticket_id: str):
        await redis.delete(f"ticket:lock:{ticket_id}")