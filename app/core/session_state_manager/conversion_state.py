from datetime import datetime, timezone
from typing import Optional, Dict
from pydantic import BaseModel, Field

CURRENT_STATE_VERSION = 2


class ConversationState(BaseModel):
    """
    Canonical conversation state object.
    """

    # ---- Core ----
    session_id: str
    version: int = CURRENT_STATE_VERSION
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # ---- Identity ----
    user_id: Optional[str] = None
    last_active_at: datetime = datetime.now(timezone.utc)

    # ---- Conversation flow ----
    active_intent: Optional[str] = None
    workflow_step: Optional[str] = None

    # ---- Data collection ----
    slots: Dict = Field(default_factory=dict)

    # ---- System controls ----
    confirmation_state: Optional[str] = None
    language: str = "en"
    tone: str = "neutral"

    # ---- Guard signals ----
    repeat_counter: int = 0
    abuse_counter: int = 0

    # ---- Traceability ----
    last_user_message: Optional[str] = None
    last_system_message: Optional[str] = None
