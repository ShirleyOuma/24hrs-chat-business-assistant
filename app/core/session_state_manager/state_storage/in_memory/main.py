import asyncio
import time

from copy import deepcopy
from typing import Optional
from app.core.session_state_manager.storage import StateStorage

class InMemoryStateStorage(StateStorage):
    def __init__(self):
        self._store = {}  # session_id -> dict
        self._lock = asyncio.Lock()

    async def get(self, session_id: str) -> Optional[dict]:
        def __init__(self):
            self._store = {}
            self._lock = asyncio.Lock()

    async def get(self, session_id: str) -> Optional[dict]:
        async with self._lock:
            entry = self._store.get(session_id)
            if not entry:
                return None

            value, expires_at = entry
            if time.time() > expires_at:
                # TTL expired → delete
                del self._store[session_id]
                return None

            return deepcopy(value)  # <-- deep copy to prevent mutations

    async def set(self, session_id: str, value: dict, ttl: int) -> None:
        async with self._lock:
            self._store[session_id] = deepcopy(value), time.time() + ttl

    async def delete(self, session_id: str) -> None:
        async with self._lock:
            self._store.pop(session_id, None)
            
            
