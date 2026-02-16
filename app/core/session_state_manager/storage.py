from typing import Optional

# -------------------------
# SessionStateManager
# -------------------------
# This is the only component allowed to read/write session state.
class StateStorage:
    """
    Abstract storage contract.
    Only SessionStateManager may call this.
    """
    async def get(self, session_id: str) -> Optional[dict]:
        raise NotImplementedError

    async def set(self, session_id: str, value: dict, ttl: int) -> None:
        raise NotImplementedError

    async def delete(self, session_id: str) -> None:
        raise NotImplementedError
