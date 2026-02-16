# tests/unit/domains/bot_engine/intents_engine/conversation_guard.py
import pytest
from datetime import datetime, timedelta, timezone
from app.domains.bot_engine.intents_engine.conversation_guard import (
    ConversationGuard,
    GuardDecision,
)

# ----------------------------------------------------
# Mock SessionState for testing
# ----------------------------------------------------
class MockSessionState:
    def __init__(self):
        # Conversation history (user messages and system actions)
        self.history = []
        # Tracked guard events
        self.tracked = []

    def track_event(self, event_type, details):
        """Track guard decisions for auditing."""
        self.tracked.append({
            "event_type": event_type,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })


# ----------------------------------------------------
# Tests for ConversationGuard
# ----------------------------------------------------

def test_allow_normal_flow():
    """Normal single message flow should be allowed."""
    guard = ConversationGuard()
    session = MockSessionState()

    session.history.append({
        "event_type": "user_message",
        "details": {"text": "hello"},
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    decision = guard.evaluate("hello", session)
    assert decision == GuardDecision.ALLOW


def test_user_repeat_warn():
    """Repeated user messages should trigger WARN."""
    guard = ConversationGuard(policy={
        "max_same_user_message": 2,
        "max_same_system_action": 3,
        "max_messages_per_minute": 15,
        "max_total_turns": 100,
        "auto_escalate_on_abuse": True
    })
    session = MockSessionState()

    # Add repeated user messages
    for _ in range(3):
        session.history.append({
            "event_type": "user_message",
            "details": {"text": "repeat"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

    decision = guard.evaluate("repeat", session)
    assert decision == GuardDecision.WARN


def test_system_stuck_interrupt():
    """Repeated system actions should trigger INTERRUPT."""
    guard = ConversationGuard(policy={
        "max_same_user_message": 3,
        "max_same_system_action": 2,
        "max_messages_per_minute": 15,
        "max_total_turns": 100,
        "auto_escalate_on_abuse": True
    })
    session = MockSessionState()

    # Add repeated system actions
    for _ in range(3):
        session.history.append({
            "event_type": "system_action",
            "details": {"action": "ask_email"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

    decision = guard.evaluate("anything", session)
    assert decision == GuardDecision.INTERRUPT


def test_spam_escalate():
    """Rapid user messages in short time should trigger ESCALATE."""
    guard = ConversationGuard(policy={
        "max_same_user_message": 3,
        "max_same_system_action": 3,
        "max_messages_per_minute": 2,  # 2 messages per minute allowed
        "max_total_turns": 100,
        "auto_escalate_on_abuse": True
    })
    session = MockSessionState()

    now = datetime.now(timezone.utc)

    # Add 3 rapid messages (10 seconds apart)
    for _ in range(3):
        session.history.append({
            "event_type": "user_message",
            "details": {"text": "spam"},
            "timestamp": (now - timedelta(seconds=10)).isoformat()
        })

    decision = guard.evaluate("spam", session)
    assert decision == GuardDecision.ESCALATE


def test_max_total_turns_escalate():
    """Exceeding max total conversation turns should trigger ESCALATE."""
    guard = ConversationGuard(policy={
        "max_same_user_message": 3,
        "max_same_system_action": 3,
        "max_messages_per_minute": 15,
        "max_total_turns": 5,  # Max 5 turns
        "auto_escalate_on_abuse": True
    })
    session = MockSessionState()

    # Add 6 user messages to exceed max_total_turns
    for _ in range(6):
        session.history.append({
            "event_type": "user_message",
            "details": {"text": "anything"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

    decision = guard.evaluate("anything", session)
    assert decision == GuardDecision.ESCALATE
