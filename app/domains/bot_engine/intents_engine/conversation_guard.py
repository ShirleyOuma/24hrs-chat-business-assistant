"""
conversation_guard.py

Enterprise Conversation Guard

Purpose:
--------
- Protects chatbot conversations against:
    🔁 Infinite loops
    🔊 Spam / abuse
    🧠 User repetition
    🤖 System repetition / stagnation
- Policy-driven and auditable
- Deterministic and rule-based
- Runs after EventRouter, before IntentExecutor / WorkflowExecutor

Usage:
------
guard = ConversationGuard()
decision = guard.evaluate(user_input="Hello", session_state=session)

Results:
---------
tests/unit/domains/bot_engine/intents_engine/conversation_guard.py::test_allow_normal_flow PASSED                                            [ 20%] 
tests/unit/domains/bot_engine/intents_engine/conversation_guard.py::test_user_repeat_warn PASSED                                             [ 40%] 
tests/unit/domains/bot_engine/intents_engine/conversation_guard.py::test_system_stuck_interrupt PASSED                                       [ 60%] 
tests/unit/domains/bot_engine/intents_engine/conversation_guard.py::test_spam_escalate PASSED                                                [ 80%] 
tests/unit/domains/bot_engine/intents_engine/conversation_guard.py::test_max_total_turns_escalate PASSED                                     [100%]

"""

from enum import Enum
from typing import Optional, List, Callable, Dict
from datetime import datetime, timezone, timedelta

from app.domains.logger.service import AppLogger
from app.domains.event_bus.schemas import SessionStateModel
# ----------------------------------------------------
# GuardDecision Enum
# ----------------------------------------------------
class GuardDecision(str, Enum):
    """
    Possible outcomes of guard evaluation.
    """
    ALLOW = "allow"           # Continue normally
    WARN = "warn"             # Gentle system warning
    INTERRUPT = "interrupt"   # Reset or redirect flow
    ESCALATE = "escalate"     # Human handoff


# ----------------------------------------------------
# GuardRule
# ----------------------------------------------------
class GuardRule:
    """
    Represents a single guard rule.

    Attributes:
        name (str): Unique rule name for logging/auditing.
        check (Callable): Function to evaluate rule.
        decision (GuardDecision): Decision returned if rule is triggered.
    """
    def __init__(self, name: str, check: Callable, decision: GuardDecision):
        self.name = name
        self.check = check
        self.decision = decision


# ----------------------------------------------------
# ConversationGuard
# ----------------------------------------------------
class ConversationGuard:
    """
    Enterprise Conversation Guard

    Responsibilities:
    -----------------
    1. Detect repeated user inputs (loop protection)
    2. Detect system stagnation (same slot/question repeated)
    3. Detect abusive / spam behavior
    4. Apply policy-driven thresholds
    5. Decide whether to allow, warn, interrupt, or escalate
    6. Never generates responses or detects intents
    """

    # -------------------------------
    # Default policy thresholds
    # -------------------------------
    DEFAULT_POLICY = {
        "max_same_user_message": 3,       # User repeating same message consecutively
        "max_same_system_action": 3,      # System repeating same action
        "max_messages_per_minute": 15,    # Spam prevention
        "max_total_turns": 100,           # Maximum conversation length
        "auto_escalate_on_abuse": True,   # Escalate automatically on spam
    }

    def __init__(self, policy: Optional[Dict] = None, rules: Optional[List[GuardRule]] = None, logger: Optional[AppLogger] = AppLogger):
        """
        Args:
            policy (dict, optional): Override default policy thresholds.
            rules (List[GuardRule], optional): Override default priority rules.
        """
        self.policy = policy or self.DEFAULT_POLICY
        self.rules: List[GuardRule] = rules or self._default_rules()
        self.logger = logger

    # --------------------------------------------------
    # Default rules (priority-based)
    # --------------------------------------------------
    def _default_rules(self) -> List[GuardRule]:
        return [
            # 1. Hard safety limits
            GuardRule(
                "max_total_turns",
                self._rule_max_total_turns,
                GuardDecision.ESCALATE,
            ),

            # 2. Abuse / rate limiting
            GuardRule(
                "spam",
                self._rule_spam,
                GuardDecision.ESCALATE
                if self.policy["auto_escalate_on_abuse"]
                else GuardDecision.INTERRUPT,
            ),

            # 3. System loop / deadlock
            GuardRule(
                "system_stuck",
                self._rule_system_stuck,
                GuardDecision.INTERRUPT,
            ),

            # 4. Soft behavioral warning
            GuardRule(
                "user_repeat",
                self._rule_user_repeat,
                GuardDecision.WARN,
            ),
        ]


    # --------------------------------------------------
    # Public API
    # --------------------------------------------------
    async def evaluate(self, user_input: str, session_state: Dict[str, SessionStateModel] ) -> GuardDecision:
        """
        Evaluate conversation safety and progress.

        Args:
            user_input (str): Raw user message
            session_state: SessionStateModel object with `history` and `track_event` methods.

        Returns:
            GuardDecision: ALLOW, WARN, INTERRUPT, ESCALATE
        """
        now = datetime.now(timezone.utc)
        text = user_input.strip().lower()

        # Evaluate rules in order of priority
        for rule in self.rules:
            if rule.check(session_state, text, now):
                self._track(session_state, f"guard:{rule.name}")
                return rule.decision

        return GuardDecision.ALLOW

    # --------------------------------------------------
    # Internal Rule Checkers
    # --------------------------------------------------
    def _rule_max_total_turns(self, session_state, *_):
        """Detect if conversation exceeds maximum total turns."""
        return len(session_state.history) > self.policy["max_total_turns"]

    def _rule_user_repeat(self, session_state, text, *_):
        """Detect user repeating same message consecutively."""
        recent = [h for h in session_state.history[-5:] if h["event_type"] == "user_message"]
        repeats = sum(1 for h in recent if h["details"].get("text", "").lower() == text)
        return repeats >= self.policy["max_same_user_message"]

    def _rule_system_stuck(self, session_state, *_):
        """Detect system repeating same action."""
        recent = [h for h in session_state.history[-6:] if h["event_type"] == "system_action"]
        if not recent:
            return False
        last_action = recent[-1]["details"].get("action")
        return sum(1 for h in recent if h["details"].get("action") == last_action) >= self.policy["max_same_system_action"]

    def _rule_spam(self, session_state, _, now):
        """Detect spam / rapid messages in last 60 seconds."""
        last_minute = [
            h for h in session_state.history
            if h["event_type"] == "user_message" and (now - datetime.fromisoformat(h["timestamp"])).total_seconds() < 60
        ]
        return len(last_minute) > self.policy["max_messages_per_minute"]

    # --------------------------------------------------
    # Tracking / Auditing
    # --------------------------------------------------
    def _track(self, session_state, reason: str):
        """
        Record guard decisions for auditing and analytics.

        Args:
            session_state: SessionStateModel object
            reason (str): Reason for guard decision
        """
        session_state.track_event(event_type="conversation_guard", details={"reason": reason})


# ----------------------------------------------------
# Mock SessionState for Testing
# ----------------------------------------------------
class MockSessionState:
    """
    Mock class for testing ConversationGuard.
    """
    def __init__(self):
        self.history = []
        self.tracked = []

    def track_event(self, event_type, details):
        self.tracked.append({"event_type": event_type, "details": details})
