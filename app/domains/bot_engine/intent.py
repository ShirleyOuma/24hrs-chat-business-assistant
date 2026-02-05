import re

from datetime import datetime, timedelta
from typing import Any, List, Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.intents.intent_detector import detect_intent
from app.domains.analytics.services import AnalyticsManager
from app.domains.bot_engine.slots import SlotsLogic
# from app.domains.tickets.services import TicketService
# from app.domains.bot_engine.handoff import HandoffLogic
from app.domains.chat.schemas import SessionState

class IntentLogic:

    def __init__(
        self,
        db: AsyncSession,
        analytics: AnalyticsManager = AnalyticsManager,
        repeat_window_seconds: int = 15,
        max_repeats: int = 2,
    ):
        self.db = db
        self.analytics = analytics
        self.slots = SlotsLogic(db)
        self.max_repeats = max_repeats
        self.repeat_window_seconds = 15

    # -------------------------------------------------
    # Intent detection
    # -------------------------------------------------
    def detect_and_prepare_intent(self, user_input, session_state, language):
        try:
            intent, confidence, slots = detect_intent(user_input)

            session_state.last_intent = intent
            session_state.intent_slots = {s["name"]: s for s in slots} if slots else {}
            session_state.collected_slots = {}

            if slots:
                detected = self.slots.extract_slots_from_text(
                    user_input,
                    list(session_state.intent_slots.keys()),
                    language=language,
                )

                session_state.collected_slots.update(
                    {k: v for k, v in detected.items() if v}
                )

                session_state.pending_slots = [
                    s for s in session_state.intent_slots
                    if s not in session_state.collected_slots
                ]

            return intent, confidence, slots

        except Exception as e:
            raise e


    # -------------------------------------------------
    # Intent detection
    # -------------------------------------------------
    # app/domains/bot_engine/conversation_guard.py


class ConversationGuard:
    def __init__(
        self,
        repeat_window_seconds: int = 15,
        max_repeats: int = 2,
    ):
        self.repeat_window_seconds = repeat_window_seconds
        self.max_repeats = max_repeats


    def is_repeat(
        self,
        session_state: SessionState,
        intent: str,
        slot_values=None
    ) -> bool:
        now = datetime.utcnow()

        # 🟢 First intent ever
        if not session_state.last_intent or not session_state.last_intent_at:
            session_state.last_intent = intent
            session_state.last_intent_at = now
            session_state.intent_repeat_count = 0
            return False

        # 🟢 Different intent → reset tracking
        if session_state.last_intent != intent:
            session_state.last_intent = intent
            session_state.last_intent_at = now
            session_state.intent_repeat_count = 0
            return False

        # 🟡 Same intent → check time window
        elapsed = now - session_state.last_intent_at

        if elapsed > timedelta(seconds=self.repeat_window_seconds):
            session_state.last_intent_at = now
            session_state.intent_repeat_count = 0
            return False

        # 🔁 Same intent within window
        session_state.intent_repeat_count += 1
        session_state.last_intent_at = now

        return session_state.intent_repeat_count >= self.max_repeats


    def update_state(
            self,
            session_state: SessionState,
            intent: str,
            slot_values: Dict[str, dict] 
        ):
            now = datetime.utcnow()
            session_state.last_intent_at = now

            if (
                session_state.last_intent == intent
                and session_state.last_slots == slot_values
            ):
                session_state.repeat_count += 1
            else:
                session_state.repeat_count = 0

            session_state.last_intent = intent
            session_state.last_slots = slot_values
            session_state.last_intent_at = now

    def evaluate(
            self,
            session_state: SessionState,
            intent: str,
            slot_values: Dict[str, dict] 
        ) -> Optional[str]:
            if not self.is_repeat(session_state, intent, slot_values):
                return None
                
            if intent == "confirmation_response" and not session_state.get("awaiting_confirmation"):
                return {
                    "text": "I’ve already got your answer 🙂"
                }

            count = session_state.repeat_count

            if count == 0:
                return None

            if count == 1:
                return "Hey again 👋 How can I help?"

            if count == 2:
                return "I’m here 🙂 What would you like to do?"

            if count >= self.max_repeats:
                session_state.awaiting_handoff_confirmation = True
                return "Would you like me to connect you to a human agent?"


