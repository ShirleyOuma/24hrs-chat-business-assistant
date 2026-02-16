from enum import Enum
from typing import Optional
from datetime import datetime

from app.core.session_state_manager.session import SessionState

class EventType(str, Enum):
    """
    High-level event categories.

    EventRouter classifies user input into one of these
    BEFORE intent detection.
    """
    SYSTEM = "system"
    WORKFLOW = "workflow"
    BUSINESS = "business"
    CONTROL = "control"
    ESCALATION = "escalation"
    FALLBACK = "fallback"


class EventRouter:
    """
    Enterprise Event Router (Rule-Based).

    Responsibilities:
    -----------------
    1. Classify the incoming user input into an event type
    2. Use deterministic rules only (NO ML / LLM)
    3. Respect current SessionState (confirmation, workflow, escalation)
    4. Run BEFORE intent detection
    5. Write result into SessionState

    Design Goals:
    -------------
    - O(1) execution time
    - Stateless (except SessionState)
    - Fully auditable
    - Safe for async & websocket usage
    These are orthogonal to intents.

    Router
    ------
    SYSTEM       → confirmations, greetings, language, help
    WORKFLOW     → step-based flows, forms, wizards
    BUSINESS     → domain-specific logic (support, sales, info)
    CONTROL      → cancel, repeat, skip, restart
    ESCALATION   → human handoff
    FALLBACK     → unknown / unsafe input
    """

    def route(
        self,
        user_input: str,
        session_state: SessionState
    ) -> EventType:
        """
        Determine the event type for the given user input.

        Args:
            user_input (str): Raw user message
            session_state (SessionState): Current session context

        Returns:
            EventType: Classified event type
        """

        text = user_input.strip().lower()

        # ---------------------------------
        # 1️⃣ Confirmation ALWAYS wins
        # ---------------------------------
        if session_state.awaiting_confirmation:
            event = EventType.SYSTEM
            self._commit(session_state, event)
            return event

        # ---------------------------------
        # 2️⃣ Escalation / Handoff
        # ---------------------------------
        if self._is_escalation_request(text):
            event = EventType.ESCALATION
            self._commit(session_state, event)
            return event

        # ---------------------------------
        # 3️⃣ Workflow in progress
        # ---------------------------------
        if session_state.workflow_step:
            event = EventType.WORKFLOW
            self._commit(session_state, event)
            return event

        # ---------------------------------
        # 4️⃣ Control commands
        # ---------------------------------
        if self._is_control_command(text):
            event = EventType.CONTROL
            self._commit(session_state, event)
            return event

        # ---------------------------------
        # 5️⃣ System-level intents
        # ---------------------------------
        if self._is_system_message(text):
            event = EventType.SYSTEM
            self._commit(session_state, event)
            return event

        # ---------------------------------
        # 6️⃣ Business intent (default)
        # ---------------------------------
        if text:
            event = EventType.BUSINESS
            self._commit(session_state, event)
            return event

        # ---------------------------------
        # 7️⃣ Fallback
        # ---------------------------------
        event = EventType.FALLBACK
        self._commit(session_state, event)
        return event

    # --------------------------------------------------
    # RULES
    # --------------------------------------------------

    def _is_escalation_request(self, text: str) -> bool:
        """
        Detect explicit human handoff requests.
        """
        return any(phrase in text for phrase in [
            "human",
            "agent",
            "support",
            "talk to someone",
            "real person",
            "customer service"
        ])

    def _is_control_command(self, text: str) -> bool:
        """
        Detect conversation control commands.
        """
        return text in {
            "cancel",
            "restart",
            "reset",
            "start over",
            "repeat",
            "go back",
            "skip"
        }

    def _is_system_message(self, text: str) -> bool:
        """
        Detect system-level messages like greetings, help, language.
        """
        return any(word in text for word in [
            "hi",
            "hello",
            "hey",
            "help",
            "language",
            "change language"
        ])

    # --------------------------------------------------
    # STATE COMMIT
    # --------------------------------------------------

    def _commit(self, session_state: SessionState, event: EventType):
        """
        Persist routing decision to SessionState.
        """
        session_state.current_event_type = event.value
        session_state.metadata["last_routed_at"] = datetime.utcnow()
