import time
from enum import Enum
from uuid import UUID
from typing import Any, Dict, List

class Mode(str, Enum):
    MENU = "menu"
    INTENT = "intent"
    AI = "ai"
    REPRESENTATIVE = "representative"


class SessionState:
    def __init__(self):
        
        # Language & mode
        self.client_id: UUID = None            # User-selected language

        # Language & mode
        self.language: str = None            # User-selected language
        self.language_confirmed = False
        self.started = False
        self.mode: str = "menu"              # Current mode: menu, ai, rep
        
        # Menu & Domain
        self.last_domain: str | None = None  # Last domain intent detected
        self.menu_stack: List[str] = []      # Track menu navigation
        self.last_entities: Dict[str, Any] = {}  # Entities detected in last message
        self.last_question: str | None = None    # Last user question
        
        # time 
        self.started_at = time.time()
        self.last_active_at = time.time()
        
        # Memory
        self.memory: Dict[str, Any] = {
            "last_user_message": None,
            "last_bot_message": None,
            "intent_history": [],
            "slot_summary": {},
            "conversation_summary": None
        }

        # Intent tracking
        self.last_intent: Optional[str] = None
        self.last_intent: str | None = None
        self.last_intent_slots: dict | None = None
        self.last_slots: List[str] = []              # slots still to ask
        self.last_intent_at: datetime | None = None
        self.repeat_count: int = 0
        self.last_question: Optional[str] = None


        # Slot Management
        self.intent_slots: Dict[str, dict] = {}        # slot definitions
        self.pending_slots: List[str] = []              # slots still to ask
        self.current_slot: Optional[str] = None         # slot awaiting answer
        self.collected_slots: Dict[str, str] = {}       # user answers

        self.handoff_context: Optional[dict]

        # Confirmation Management
        self.awaiting_confirmation: dict | None

        # Tickets
        self.ticket_id: dict | None

    def touch(self):
        self.last_active_at = time.time()

    def reset_intent(self):
        self.last_intent = None
        self.intent_slots = {}
        self.pending_slots = []
        self.current_slot = None
        self.collected_slots = {}

    def to_dict(self):
        return self.__dict__

    def restore(self, data: dict):
        self.__dict__.update(data)

    @classmethod
    def from_dict(cls, data: dict):
        obj = cls()

        # Core fields
        obj.language = data.get("language")
        obj.collected_slots = data.get("collected_slots", {})

        # Optional / extended fields
        obj.last_intent = data.get("last_intent")
        obj.mode = Mode.REPRESENTATIVE.value
        obj.memory["intent_history"].append(data.get("intent"))

        # Metadata (safe storage)
        if "metadata" in data:
            obj.memory["metadata"] = data["metadata"]

        return obj