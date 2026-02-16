import time

from enum import Enum
from fastapi import WebSocket
from dataclasses import dataclass
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional, Any, Dict, List

from app.domains.event_bus.session import SessionState
from app.core.websocket.managers.client import conn_manager

# ----------------------------------------------------
# CHAT MESSAGE 
# ----------------------------------------------------
class ChatMessage(BaseModel):
    client_id: str
    user_text: str
    session_state: SessionState
    language: str
    webSocket: WebSocket

    model_config = {
        "arbitrary_types_allowed": True
    }

    # @classmethod
    # def __get_pydantic_core_schema__(cls, source, handler):
    #     from pydantic_core import core_schema
    #     return core_schema.any_schema()  # treat as "any type"

class ChatReplyMessage():
    client_id: str
    user_text: str
    session_state: SessionState
    language: str
    webSocket: WebSocket

    model_config = {
        "arbitrary_types_allowed": True
    }

    # @classmethod
    # def __get_pydantic_core_schema__(cls, source, handler):
    #     from pydantic_core import core_schema
    #     return core_schema.any_schema()  # treat as "any type"

# ----------------------------------------------------
# CHAT MODE 
# ----------------------------------------------------
class Mode(str, Enum):
    MENU = "menu"
    INTENT = "intent"
    AI = "ai"
    REPRESENTATIVE = "representative"

class EventType(str, Enum):
    SYSTEM = "system"
    DOMAIN = "domain"
    WORKFLOW = "workflow"
    HANDOFF = "handoff"
    UNKNOWN = "unknown"

# ----------------------------------------------------
# CHAT ROUTING 
# ----------------------------------------------------
@dataclass
class RoutingResult:
    event_type: EventType
    confidence: float
    reason: str
    policy_flags: Dict[str, Any] = None


class SessionStateModel(BaseModel):

    # -------------------------------
    # ---- Core ----
    # -------------------------------
    session_id: Optional[str] = None
    version: int = 0
    created_at: datetime = datetime.now(timezone.utc)
    last_updated_at: datetime = datetime.now(timezone.utc)

    # -------------------------------
    # User & Session Metadata
    # -------------------------------
    client_id: Optional[str] = None
    session_started_at: datetime = datetime.now(timezone.utc)

    # -------------------------------
    # Slots / Data Collection
    # -------------------------------
    active_intent: Optional[str] = None
    slots: Dict[str, Any] = {}
    intent_slots: Dict[str, Dict[str, Any]] = {}
    collected_slots: Dict[str, Any] = {}
    pending_slots: List[str] = []

    # -------------------------------
    # Workflow / Conditional State
    # -------------------------------
    workflow_step: Optional[str] = None
    awaiting_confirmation: Optional[str] = None
    context: Dict[str, Any] = {}

    # -------------------------------
    # Tone & Policy
    # -------------------------------
    tone: str = "neutral"
    policy_flags: Dict[str, Any] = {}

    #  -------------------------------
    # Event & History Tracking
    # -------------------------------
    history: List[Dict[str, Any]] = []

    # -------------------------------
    # Guard & Controls
    # -------------------------------
    confirmation_state: Optional[str] = None
    language: str = "en"
    repeat_counter: int = 0
    abuse_counter: int = 0

    # -------------------------------
    # Traceability
    # -------------------------------
    last_intent: Optional[str] = None
    last_intent_at: Optional[datetime] = None
    last_user_message: Optional[str] = None
    last_system_message: Optional[str] = None
