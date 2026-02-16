import time

from enum import Enum
from uuid import UUID, uuid4
from typing import Optional, Any, Dict, List
from datetime import datetime, timezone
from dataclasses import dataclass

from app.core.websocket.managers.client import conn_manager


# ----------------------------------------------------
# CHAT SESSION 
# ----------------------------------------------------
# 3️⃣ SessionState Data Model
# SessionState
# ├── session_id
# ├── user_id
# ├── language
# ├── current_event_type
# ├── last_intent
# ├── intent_history
# ├── awaiting_confirmation
# ├── confirmation_target
# ├── intent_slots
# ├── collected_slots
# ├── pending_slots
# ├── workflow_step
# ├── tone
# ├── tone_locked
# ├── policy_flags
# ├── escalation_state
# ├── metadata
# └── timestamps

CURRENT_STATE_VERSION = 2

class EscalationState(str, Enum):
    NONE = "none"
    REQUESTED = "requested"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    
class SessionState:
    """
    SessionState Manager

    Responsibilities:
    -----------------
    1. Track current conversation context and history.
    2. Store collected and pending slots for the current intent.
    3. Manage workflow steps, tone, and policy flags.
    4. Track confirmation requests, conditional flows, and system/user events.
    5. Restore and persist state to Redis or other stores.
    """

    def __init__(self):

        # -------------------------------
        # ---- Core ----
        # -------------------------------
        self.session_id: Optional[str] = None
        self.version: int = CURRENT_STATE_VERSION
        self.created_at: datetime = datetime.now(timezone.utc)
        self.last_updated_at: datetime = datetime.now(timezone.utc)

        # -------------------------------
        # User & Session Metadata
        # -------------------------------
        self.client_id: Optional[str] = None
        self.session_started_at: datetime = datetime.now(timezone.utc)

        # -------------------------------
        # Slots / Data Collection
        # -------------------------------
        self.active_intent: Optional[str] = None
        self.slots: Dict[str, Any] = {}
        self.intent_slots: Dict[str, Dict[str, Any]] = {}
        self.collected_slots: Dict[str, Any] = {}
        self.pending_slots: List[str] = []

        # -------------------------------
        # Workflow / Conditional State
        # -------------------------------
        self.workflow_step: Optional[str] = None
        self.awaiting_confirmation: Optional[str] = None
        self.context: Dict[str, Any] = {}

        # -------------------------------
        # Tone & Policy
        # -------------------------------
        self.tone: str = "neutral"
        self.policy_flags: Dict[str, Any] = {}
        self.tone_locked: bool= False
        self.tone_source: str = {}

        # -------------------------------
        # Event & History Tracking
        # -------------------------------
        self.history: List[Dict[str, Any]] = []

        # -------------------------------
        # Guard & Controls
        # -------------------------------
        self.confirmation_state: Optional[str] = None
        self.language: str = "en"
        self.repeat_counter: int = 0
        self.abuse_counter: int = 0

        # -------------------------------
        # Traceability
        # -------------------------------
        self.last_intent: Optional[str] = None
        self.last_intent_at: Optional[datetime] = None
        self.last_user_message: Optional[str] = None
        self.last_system_message: Optional[str] = None
        self.events: list[dict] = []

        # -------------------------------
        # META DATA
        # -------------------------------
        # Metadata / Extensibility
        self.metadata: Dict[str, Any] = {}

    # -------------------------------
    # Session Factory
    # -------------------------------
    @classmethod
    def create_new(
        cls,
        client_id: Optional[str] = None,
        session_id: Optional[str] = uuid4,
        language: str = "en",
        tone: str = "neutral",
    ) -> "SessionState":
        """
        Factory method to create a fully initialized new session object.

        Ensures:
        - Proper timestamps
        - Clean history
        - Default flags reset
        """

        instance = cls()

        now = datetime.now(timezone.utc)

        instance.session_id = session_id
        instance.client_id = client_id
        instance.language = language
        instance.tone = tone

        instance.created_at = now
        instance.session_started_at = now
        instance.last_updated_at = now

        # Explicit reset of dynamic state
        instance.history = []
        instance.slots = {}
        instance.intent_slots = {}
        instance.collected_slots = {}
        instance.pending_slots = []
        instance.policy_flags = {}
        instance.context = {}

        return instance


    # -------------------------------
    # Restore session from saved state
    # -------------------------------
    def restore(self, data: Dict[str, Any]):

        def parse_dt(value):
            if isinstance(value, str):
                return datetime.fromisoformat(value)
            return value

        for key, value in data.items():

            if key in {
                "created_at",
                "last_updated_at",
                "session_started_at",
                "last_intent_at",
            }:
                value = parse_dt(value)

            setattr(self, key, value)

    # -------------------------------
    # Serialize state for persistence
    # -------------------------------
    def serialize(self) -> Dict[str, Any]:
        """
        Convert session state into a JSON-safe dictionary.
        """

        def dt(value):
            return value.isoformat() if isinstance(value, datetime) else value

        return {
            "session_id": self.session_id,
            "version": self.version,
            "created_at": dt(self.created_at),
            "last_updated_at": dt(self.last_updated_at),

            "client_id": self.client_id,
            "session_started_at": dt(self.session_started_at),

            "active_intent": self.active_intent,
            "slots": self.slots,
            "intent_slots": self.intent_slots,
            "collected_slots": self.collected_slots,
            "pending_slots": self.pending_slots,

            "workflow_step": self.workflow_step,
            "awaiting_confirmation": self.awaiting_confirmation,
            "context": self.context,

            "tone": self.tone,
            "policy_flags": self.policy_flags,

            "history": self.history,

            "confirmation_state": self.confirmation_state,
            "language": self.language,
            "repeat_counter": self.repeat_counter,
            "abuse_counter": self.abuse_counter,

            "last_intent": self.last_intent,
            "last_intent_at": dt(self.last_intent_at),
            "last_user_message": self.last_user_message,
            "last_system_message": self.last_system_message,
        }


    # -------------------------------
    # Slot Management
    # -------------------------------
    def collect_slot(self, slot_name: str, value: Any):
        """
        Add a collected slot value and remove it from pending slots.
        """
        self.collected_slots[slot_name] = value
        if slot_name in self.pending_slots:
            self.pending_slots.remove(slot_name)

    def set_pending_slots(self, slot_names: List[str]):
        """
        Set pending slots for current intent
        """
        self.pending_slots = slot_names

    # -------------------------------
    # Workflow Step Management
    # -------------------------------
    def set_workflow_step(self, step_name: str):
        self.workflow_step = step_name

    def advance_step(self, next_step: str):
        """
        Move to the next workflow step
        """
        self.workflow_step = next_step

    # -------------------------------
    # Tone / Policy Management
    # -------------------------------
    def lock_tone(self, tone: str):
        self.tone = tone

    def set_policy_flag(self, key: str, value: Any):
        self.policy_flags[key] = value

    # -------------------------------
    # Confirmation Management
    # -------------------------------
    def request_confirmation(self, intent_tag: str):
        """
        Mark that the system is awaiting Yes/No confirmation for an intent.
        """
        self.awaiting_confirmation = intent_tag

    def clear_confirmation(self):
        self.awaiting_confirmation = None

    # -------------------------------
    # History Tracking
    # -------------------------------
    def track_event(self, event_type: str, details: Optional[Dict[str, Any]] = None):
        """
        Append an event to session history
        """
        self.history.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "details": details or {},
        })

    

    def log_event(self, name: str, payload: dict | None = None):
        """
        Internal structured event logging.
        Used by ToneEngine, SlotFlowEngine, ConfirmationEngine, etc.

        Stores structured timeline for:
        - Analytics
        - Debugging
        - Replay
        - Compliance
        """

        from datetime import datetime

        event = {
            "event": name,
            "payload": payload or {},
            "timestamp": datetime.utcnow().isoformat(),
        }

        self.events.append(event)


