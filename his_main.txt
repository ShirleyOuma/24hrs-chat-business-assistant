from typing import Any, List, Dict, Optional, Tuple
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.tone_engine.main import ToneEngine

# -------------------------
# Core Handlers
# -------------------------
from .detector import IntentDetector
from app.core.session_state_manager.session import SessionState
from app.core.websocket.managers.client import conn_manager as ws_conn
from app.core.websocket.managers.types import SystemMessageType

# -------------------------
# Domain Handlers
# -------------------------
from app.domains.analytics.services import AnalyticsManager
from app.domains.bot_engine.slots import SlotsLogic, SlotFlowEngine
# Intent Engine
from .system.confirmation import ConfirmationLogic
from .system.handoff import HandoffLogic

class IntentLogic:
    """
    Enterprise Intent Framework

    Responsibilities:
    -----------------
    1. Detect and prioritize intents (system, transactional, conditional, domain-specific)
    2. Manage multi-step workflows, slot extraction, and validation
    3. Enforce tone using ToneEngine
    4. Handle confirmations, iterative steps, follow-ups
    5. Trigger human handoff when needed
    6. Track analytics at every step
    7. Provide fallback-safe responses
    """

    def __init__(
        self,
        db: AsyncSession,
        repeat_window_seconds: Optional[int] = 15,
        max_repeats: Optional[int] = 2,
        tone_engine: Optional[ToneEngine] = None 
    ):
        # Database session
        self.db = db
        # Analytics manager (event tracking, SLA reporting)
        self.analytics = AnalyticsManager(db=db) or None
        # Slot extraction and flow management
        self.slots = SlotsLogic(db)
        self.slot_engine = SlotFlowEngine(db=db, analytics=self.analytics)
        # Tone management for conversational style / brand voice
        self.tone_engine = ToneEngine(db, analytics=self.analytics,)
        # Confirmation logic for yes/no responses in multi-step workflows
        self.confirmation = ConfirmationLogic()
        # Human handoff for fallback, critical intents, or SLA escalation
        self.handoff = HandoffLogic(db)
        # Repeat detection (limit repetitive messages)
        self.max_repeats = max_repeats
        self.repeat_window_seconds = repeat_window_seconds
        # Intent detection / NLU / rules engine
        self.intent_detector = IntentDetector(db, tone_engine=self.tone_engine,  analytics=self.analytics, slots_flow_engine=self.slot_engine)

    # --------------------------
    # Async Router / Main Entry
    # --------------------------
    async def router(
        self,
        user_text: str,
        session_state: SessionState,
        language: str,
        websocket: ws_conn
    ):
        """
        Main entry point for processing user messages.

        Steps:
        1. Detect intent & extract slots
        2. Handle system-level intents: confirmation, handoff, greeting
        3. Handle business, transactional, or support flows
        4. Handle fallback or unknown inputs
        5. Track analytics for each step

        Args:
            client_id: Unique client session identifier
            user_text: User input message
            session_state: SessionState object for current conversation
            language: Language code for NLP/slot extraction
            websocket: WebSocket connection for real-time response
        """

        CLIENT_ID = session_state.client_id

        try:
            # 1️⃣ Detect intent
            metadata = self.intent_detector.detect_and_prepare_intent(
                user_input=user_text,
                session_state=session_state,
                language=language
            )
            intent = metadata.tag
            confidence = metadata.confidence
            slots = metadata.slots

            print(f"[INTENTS] {metadata}")
            print(f"[CONFIDENCE] {confidence}")
            print(f"[SLOTS] {slots}")

            # Update session state with detected intent and slots
            session_state.last_confidence = confidence
            session_state.pending_slots = [s["name"] for s in slots] if slots else []
            session_state.intent_slots = {s["name"]: s for s in slots} if slots else {}

            # 2️⃣ Handle confirmation responses
            if intent == "confirmation_response":
                confirmed = await self.confirmation.process_confirmation(user_text, session_state)
                # =======================================================
                # TODO Log INtent Analytics here
                # track_intent(session_state, intent, confidence, slots)
                # =======================================================
                return confirmed

            # 3️⃣ Handle human handoff
            if intent == "human_handoff" or await self.handoff.check_handoff(session_state):
                session_state.handoff_required = True
                # =======================================================
                # TODO Log INtent Analytics here
                # track_intent(session_state, intent, confidence, slots)
                # =======================================================
                await websocket.send(client_id=CLIENT_ID, message="Connecting you to a human agent...")
                return

            # 4️⃣ Handle greetings / salutations
            if intent in ["greeting", "salutation"]:
                if not session_state.tone_locked:
                    self.tone_engine.resolve_and_lock(
                        session_state=session_state,
                        intent=intent,
                        explicit_tone=session_state.collected_slots.get("politeness"),
                        business_type="enterprise",
                    )

                # Extract any slot values from text
                if slots:
                    detected_slots = self.slot_engine.extract_values_from_text(
                        user_text,
                        list(session_state.intent_slots.keys()),
                        language
                    )
                    session_state.collected_slots.update({k: v for k, v in detected_slots.items() if v})
                    session_state.pending_slots = [s for s in session_state.intent_slots if s not in session_state.collected_slots]

                # Generate response
                response = self.slots.process_greetings_response(user_text, session_state.collected_slots)
                await websocket.send(client_id=CLIENT_ID, message=response)
                
                # =======================================================
                # TODO Log INtent Analytics here
                # track_intent(session_state, intent, confidence, slots)
                # =======================================================
                return

            # 5️⃣ Handle business, transactional, or support flows
            if intent in ["business_info", "support", "data_collection"]:
                if session_state.pending_slots:
                    next_slot_name = session_state.pending_slots.pop(0)
                    session_state.current_slot = session_state.intent_slots.get(next_slot_name)
                    question = session_state.current_slot.get("question", "Please provide a value.")
                    await websocket.send(client_id=CLIENT_ID, message=question)
                await AnalyticsLogic(self.analytics).track_intent(session_state, intent, confidence, slots)
                return

            # 6️⃣ Fallback / unknown input
            if intent == "fallback":
                await websocket.send(client_id=CLIENT_ID, message="Sorry, I didn’t understand that. Could you rephrase?")
                await AnalyticsLogic(self.analytics).track_intent(session_state, intent, confidence, slots)
                return

        except RuntimeError as e:
            raise e

        except Exception as e:
            raise e