
# SessionStateManager
# ├── StateStorage (interface)
# │   ├── InMemoryStateStorage (reference)
# │   └── RedisStateStorage (prod-ready stub)
# ├── SessionState (versioned schema)
# ├── Migration Engine
# ├── TTL Policy Resolver
# └── Safety Reset Logic
from uuid import uuid4
from datetime import datetime, timezone
from typing import Optional
from copy import deepcopy

from .storage import StateStorage
from .session import SessionState
from .storage import StateStorage
from .policy import SESSION_TTL_POLICY
from app.domains.logger.service import AppLogger


# Plugging Into Your Existing Pipeline
# Request Lifecycle (Already Matches Your Design)
#     User Input
#     ↓
#     SessionStateManager.load()
#     ↓
#     ConversationGuard.check(state)
#     ↓
#     SystemIntentExecutor / WorkflowExecutor
#     ↓
#     SessionStateManager.save()


# Example FastAPI Dependency
#     async def get_conversation_state(
#         request: Request,
#         manager: SessionStateManager = Depends(get_state_manager),
#     ) -> SessionState:
#         session_id = request.headers.get("X-Session-Id")
#         return await manager.load(session_id)

# Guard Triggered Reset
#     if guard.should_reset(state):
#         state = await state_manager.reset(state.session_id)

#     Workflow Step Persistence
#     state.active_intent = intent.name
#     state.workflow_step = next_step
#     state.slots.update(collected_slots)

#     await state_manager.save(state, context="workflow")

# Failure & Safety Rules
#   - Scenario	Outcome
#   - Corrupt state	Hard reset
#   - Unknown version	Reject + reset
#   - TTL expired	New session
#   - Abuse detected	Short TTL
#   - Loop detected	Soft reset

class SessionStateManager:
    """
    Session State Manager
    ---------------------
    Owns lifecycle, TTL, validation, and migration
    of conversation state.

    Responsibilities:
    -----------------
    ✔ Load / save conversation state
    ✔ TTL enforcement
    ✔ Version migration
    ✔ Reset & recovery
    ✔ Serialization safety
    """
    def __init__(self, storage: StateStorage, logger: Optional[AppLogger] = AppLogger):
        self.storage = storage
        self.logger = logger()

    # --------------------
    # Public API
    # --------------------
    async def load(self, session_id: Optional[str]) -> SessionState:
        if not session_id:
            return self._new_state()

        raw = await self.storage.get(session_id)
        if not raw:
            return self._new_state(session_id)

        try:
            self._validate_state_from_storage(raw)
            return self._deserialize(raw)
        except Exception:
            # corrupted → reset
            await self.storage.delete(session_id)
            return self._new_state(session_id)

    async def save(self, state: SessionState, context: str = "active"):
        self._validate_state_for_storage(state)
        state.last_updated_at = datetime.now(timezone.utc)
        ttl = SESSION_TTL_POLICY.get(context, SESSION_TTL_POLICY["active"])
        await self.storage.set(state.session_id, self._serialize(state), ttl)

    async def reset(self, session_id: str, hard: bool = False) -> SessionState:
        if hard:
            await self.storage.delete(session_id)
            return self._new_state()
        state = self._new_state(session_id)
        await self.save(state)
        return state

    # --------------------
    # Internal Helpers
    # --------------------
    def _new_state(self, session_id: Optional[str] = None) -> SessionState:
        session = SessionState()
        return session.create_new(client_id=session_id or str(uuid4()))

    def _serialize(self, state: SessionState) -> dict:
        # Only pick the attributes we actually store
        return {
            "session_id": state.session_id,
            "version": state.version,
            "created_at": state.created_at.isoformat(),
            "last_updated_at": state.last_updated_at.isoformat(),
            "workflow_step": state.workflow_step,
            "slots": dict(state.slots) if state.slots else {},
            "confirmation_state": state.confirmation_state,
            "user_id": state.user_id,
            "active_intent": state.active_intent,
            "language": state.language,
            "tone": state.tone,
            "repeat_counter": state.repeat_counter,
            "abuse_counter": state.abuse_counter,
            "last_user_message": state.last_user_message,
            "last_system_message": state.last_system_message,
        }
        

    def _deserialize(self, raw: dict) -> SessionState:
        raw = deepcopy(raw)
        raw["created_at"] = datetime.fromisoformat(raw["created_at"])
        raw["last_updated_at"] = datetime.fromisoformat(raw["last_updated_at"])
        raw["slots"] = raw.get("slots") or {}
        return SessionState(**raw)


    def _validate_state_for_storage(self, state: SessionState):
        if not isinstance(state.workflow_step, (str, type(None))):
            raise ValueError("workflow_step must be str or None")
        if not isinstance(state.slots, dict):
            raise ValueError("slots must be a dict")
        # optional: check confirmation_state type
        if state.confirmation_state is not None and not isinstance(state.confirmation_state, str):
            raise ValueError("confirmation_state must be str or None")

    def _validate_state_from_storage(self, raw: dict):
        required_keys = ["session_id", "workflow_step", "slots", "confirmation_state", "created_at", "last_updated_at"]
        for k in required_keys:
            if k not in raw:
                raise ValueError(f"Missing key in stored state: {k}")
        if not isinstance(raw["slots"], dict):
            raise ValueError("slots must be a dict")
        if raw["workflow_step"] is not None and not isinstance(raw["workflow_step"], str):
            raise ValueError("workflow_step must be str or None")