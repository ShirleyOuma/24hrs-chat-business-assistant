import time
from enum import Enum
from uuid import UUID
from typing import Any, Dict, List, Optional
from datetime import datetime


class Mode(str, Enum):
    MENU = "menu"
    INTENT = "intent"
    AI = "ai"
    REPRESENTATIVE = "representative"


class ConversationStage(Enum):
    """Track conversation flow for multi-turn dialogues"""
    GENERAL = "general"
    FAQ_FOLLOWUP = "faq_followup"
    SERVICE_FOLLOWUP = "service_followup"
    LEAD_CAPTURE_NAME = "lead_capture_name"
    LEAD_CAPTURE_CONTACT = "lead_capture_contact"
    LEAD_CAPTURE_CONFIRM = "lead_capture_confirm"
    SATISFACTION_CHECK = "satisfaction_check"   # NEW
    CLOSED = "closed"


class SessionState:
    def __init__(self):

        # Client & Session
        self.client_id: Optional[str] = None

        # Language & mode
        self.language: str = "en"
        self.detected_language: str = "en"
        self.language_confirmed: bool = False
        self.started: bool = False
        self.mode: str = "menu"

        # Menu & Domain
        self.last_domain: Optional[str] = None
        self.menu_stack: List[str] = []
        self.last_entities: Dict[str, Any] = {}
        self.last_question: Optional[str] = None

        # Time tracking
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
        self.last_intent_slots: Optional[dict] = None
        self.last_slots: List[str] = []
        self.last_intent_at: Optional[datetime] = None
        self.repeat_count: int = 0
        self.intent_repeat_count: int = 0
        self.fallback_count: int = 0

        # Slot Management
        self.intent_slots: Dict[str, dict] = {}
        self.pending_slots: List[str] = []
        self.current_slot: Optional[str] = None
        self.collected_slots: Dict[str, str] = {}

        # Handoff
        self.handoff_context: Optional[dict] = None
        self.last_user_input: str = ""

        # Confirmation Management
        self.awaiting_confirmation: Optional[dict] = None
        self.awaiting_handoff_confirmation: bool = False

        # ========================================
        # Conversation Flow Management
        # ========================================
        self.conversation_stage: ConversationStage = ConversationStage.GENERAL
        self.last_bot_question: Optional[str] = None

        # ========================================
        # Lead Capture Fields
        # ========================================
        self.captured_name: Optional[str] = None
        self.captured_email: Optional[str] = None
        self.captured_phone: Optional[str] = None
        self.inquiry_topic: Optional[str] = None
        self.additional_notes: Optional[str] = None

        # ========================================
        # NEW: Tone Management (Enterprise Feature)
        # ========================================
        self.detected_tone: str = "neutral"     # casual, formal, neutral
        self.tone_locked: bool = False           # Once locked, don't change

        # ========================================
        # NEW: Step Navigation (Go Back / Skip)
        # ========================================
        self.conversation_history: List[Dict[str, Any]] = []
        self.current_step_index: int = 0

        # ========================================
        # NEW: Satisfaction Tracking
        # ========================================
        self.last_satisfaction_check: Optional[datetime] = None
        self.satisfaction_given: bool = False
        self.satisfaction_score: Optional[str] = None   # yes/no

    # -------------------------------------------------------
    # STEP HISTORY HELPERS
    # -------------------------------------------------------

    def push_step(self, stage: str, question: str, intent: str = ""):
        """Save current step to history for go-back support"""
        self.conversation_history.append({
            "stage": stage,
            "question": question,
            "intent": intent,
            "index": self.current_step_index
        })
        self.current_step_index += 1

    def pop_step(self) -> Optional[Dict]:
        """Go back one step"""
        if len(self.conversation_history) > 1:
            self.conversation_history.pop()  # Remove current
            return self.conversation_history[-1]  # Return previous
        return None

    def touch(self):
        """Update last activity timestamp"""
        self.last_active_at = time.time()

    def reset_intent(self):
        """Clear intent-related state"""
        self.last_intent = None
        self.intent_slots = {}
        self.pending_slots = []
        self.current_slot = None
        self.collected_slots = {}
        self.fallback_count = 0

    def reset_lead_capture(self):
        """Clear lead capture data"""
        self.captured_name = None
        self.captured_email = None
        self.captured_phone = None
        self.inquiry_topic = None
        self.additional_notes = None

    def to_dict(self) -> dict:
        """Serialize to dict for Redis storage"""
        return {
            # Core
            "client_id": self.client_id,
            "language": self.language,
            "detected_language": self.detected_language,
            "language_confirmed": self.language_confirmed,
            "started": self.started,
            "mode": self.mode,

            # Domain
            "last_domain": self.last_domain,
            "menu_stack": self.menu_stack,
            "last_entities": self.last_entities,
            "last_question": self.last_question,

            # Time
            "started_at": self.started_at,
            "last_active_at": self.last_active_at,

            # Memory
            "memory": self.memory,

            # Intent
            "last_intent": self.last_intent,
            "last_intent_slots": self.last_intent_slots,
            "last_slots": self.last_slots,
            "last_intent_at": self.last_intent_at.isoformat() if self.last_intent_at else None,
            "repeat_count": self.repeat_count,
            "intent_repeat_count": self.intent_repeat_count,
            "fallback_count": self.fallback_count,

            # Slots
            "intent_slots": self.intent_slots,
            "pending_slots": self.pending_slots,
            "current_slot": self.current_slot,
            "collected_slots": self.collected_slots,

            # Handoff
            "handoff_context": self.handoff_context,
            "last_user_input": self.last_user_input,
            "awaiting_confirmation": self.awaiting_confirmation,
            "awaiting_handoff_confirmation": self.awaiting_handoff_confirmation,
            

            # Conversation flow
            "conversation_stage": self.conversation_stage.value,
            "last_bot_question": self.last_bot_question,

            # Lead capture
            "captured_name": self.captured_name,
            "captured_email": self.captured_email,
            "captured_phone": self.captured_phone,
            "inquiry_topic": self.inquiry_topic,
            "additional_notes": self.additional_notes,

            # NEW: Tone
            "detected_tone": self.detected_tone,
            "tone_locked": self.tone_locked,

            # NEW: Step Navigation
            "conversation_history": self.conversation_history,
            "current_step_index": self.current_step_index,

            # NEW: Satisfaction
            "last_satisfaction_check": self.last_satisfaction_check.isoformat() if self.last_satisfaction_check else None,
            "satisfaction_given": self.satisfaction_given,
            "satisfaction_score": self.satisfaction_score,
        }

    def restore(self, data: dict):
        """Restore from dict"""
        # Core
        self.client_id = data.get("client_id")
        self.language = data.get("language", "en")
        self.detected_language = data.get("detected_language", "en")
        self.language_confirmed = data.get("language_confirmed", False)
        self.started = data.get("started", False)
        self.mode = data.get("mode", "menu")

        # Domain
        self.last_domain = data.get("last_domain")
        self.menu_stack = data.get("menu_stack", [])
        self.last_entities = data.get("last_entities", {})
        self.last_question = data.get("last_question")

        # Time
        self.started_at = data.get("started_at", time.time())
        self.last_active_at = data.get("last_active_at", time.time())

        # Memory
        self.memory = data.get("memory", {
            "last_user_message": None,
            "last_bot_message": None,
            "intent_history": [],
            "slot_summary": {},
            "conversation_summary": None
        })

        # Intent
        self.last_intent = data.get("last_intent")
        self.last_intent_slots = data.get("last_intent_slots")
        self.last_slots = data.get("last_slots", [])

        last_intent_at_str = data.get("last_intent_at")
        if last_intent_at_str:
            try:
                self.last_intent_at = datetime.fromisoformat(last_intent_at_str)
            except:
                self.last_intent_at = None
        else:
            self.last_intent_at = None

        self.repeat_count = data.get("repeat_count", 0)
        self.intent_repeat_count = data.get("intent_repeat_count", 0)
        self.fallback_count = data.get("fallback_count", 0)

        # Slots
        self.intent_slots = data.get("intent_slots", {})
        self.pending_slots = data.get("pending_slots", [])
        self.current_slot = data.get("current_slot")
        self.collected_slots = data.get("collected_slots", {})

        # Handoff
        self.handoff_context = data.get("handoff_context")
        self.last_user_input = data.get("last_user_input", "")
        self.awaiting_confirmation = data.get("awaiting_confirmation")
        self.awaiting_handoff_confirmation = data.get("awaiting_handoff_confirmation", False)
        

        # Conversation flow
        stage_value = data.get("conversation_stage", "general")
        try:
            self.conversation_stage = ConversationStage(stage_value)
        except:
            self.conversation_stage = ConversationStage.GENERAL

        self.last_bot_question = data.get("last_bot_question")

        # Lead capture
        self.captured_name = data.get("captured_name")
        self.captured_email = data.get("captured_email")
        self.captured_phone = data.get("captured_phone")
        self.inquiry_topic = data.get("inquiry_topic")
        self.additional_notes = data.get("additional_notes")

        # NEW: Tone
        self.detected_tone = data.get("detected_tone", "neutral")
        self.tone_locked = data.get("tone_locked", False)

        # NEW: Step Navigation
        self.conversation_history = data.get("conversation_history", [])
        self.current_step_index = data.get("current_step_index", 0)

        # NEW: Satisfaction
        sat_check_str = data.get("last_satisfaction_check")
        if sat_check_str:
            try:
                self.last_satisfaction_check = datetime.fromisoformat(sat_check_str)
            except:
                self.last_satisfaction_check = None
        else:
            self.last_satisfaction_check = None

        self.satisfaction_given = data.get("satisfaction_given", False)
        self.satisfaction_score = data.get("satisfaction_score")

    @classmethod
    def from_dict(cls, data: dict):
        """Create SessionState from dict"""
        obj = cls()
        obj.restore(data) 
        return obj