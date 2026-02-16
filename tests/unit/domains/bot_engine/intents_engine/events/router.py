"""
EventRouter Unit Tests
======================

Scope:
------
These tests validate ONLY deterministic routing behavior.
No LLMs, no DB calls, no side effects.

What is tested:
---------------
✔ Confirmation has highest priority
✔ Escalation requests
✔ Workflow continuation
✔ Control commands
✔ System messages
✔ Business default routing
✔ Fallback behavior
✔ SessionState mutation (_commit)

What is NOT tested:
-------------------
✘ Intent detection
✘ Slot extraction
✘ LLM calls
✘ Persistence layers

pytest tests/unit/domains/bot_engine/intents_engine/events/router.py -v

"""

import pytest
from datetime import datetime
from typing import Optional

# -------------------------
# System Under Test
# -------------------------
from app.domains.event_bus.events import EventRouter, EventType


# -------------------------
# Minimal Mock SessionState
# -------------------------
class MockSessionState:
    """
    Minimal SessionState stub.

    Only fields used by EventRouter are implemented.
    """
    def __init__(
        self,
        awaiting_confirmation: bool = False,
        workflow_step: Optional[str] = None,
        client_id: str = "test-client",
    ):
        self.awaiting_confirmation = awaiting_confirmation
        self.workflow_step = workflow_step
        self.client_id = client_id

        self.current_event_type = None
        self.metadata = {}


# -------------------------
# Mock Analytics
# -------------------------
class MockAnalytics:
    def __init__(self):
        self.events = []

    def track_event(self, name, payload):
        self.events.append((name, payload))


# -------------------------
# Pytest Fixtures
# -------------------------
@pytest.fixture
def analytics():
    return MockAnalytics()


@pytest.fixture
def db():
    """
    DB is not used by EventRouter, but constructor requires it.
    """
    return None


# =========================================================
# TESTS
# =========================================================

@pytest.mark.asyncio
async def test_confirmation_always_wins(db, analytics):
    """
    If awaiting_confirmation is True,
    routing must always return SYSTEM.
    """
    session = MockSessionState(awaiting_confirmation=True)

    router = EventRouter(db, session, analytics)
    event = await router.route("yes")

    assert event == EventType.SYSTEM
    assert session.current_event_type == EventType.SYSTEM.value


@pytest.mark.asyncio
async def test_escalation_request(db, analytics):
    """
    Explicit human handoff requests → ESCALATION.
    """
    session = MockSessionState()

    router = EventRouter(db, session, analytics)
    event = await router.route("I want to talk to a human")

    assert event == EventType.ESCALATION
    assert session.current_event_type == EventType.ESCALATION.value


@pytest.mark.asyncio
async def test_workflow_in_progress(db, analytics):
    """
    If workflow_step exists, route to WORKFLOW.
    """
    session = MockSessionState(workflow_step="collect_email")

    router = EventRouter(db, session, analytics)
    event = await router.route("test@example.com")

    assert event == EventType.WORKFLOW
    assert session.current_event_type == EventType.WORKFLOW.value


@pytest.mark.asyncio
async def test_control_command(db, analytics):
    """
    Control keywords → CONTROL.
    """
    session = MockSessionState()

    router = EventRouter(db, session, analytics)
    event = await router.route("cancel")

    assert event == EventType.CONTROL
    assert session.current_event_type == EventType.CONTROL.value


@pytest.mark.asyncio
async def test_system_message(db, analytics):
    """
    Greetings and help → SYSTEM.
    """
    session = MockSessionState()

    router = EventRouter(db, session, analytics)
    event = await router.route("hello there")

    assert event == EventType.SYSTEM
    assert session.current_event_type == EventType.SYSTEM.value


@pytest.mark.asyncio
async def test_business_default(db, analytics):
    """
    Any normal user input defaults to BUSINESS.
    """
    session = MockSessionState()

    router = EventRouter(db, session, analytics)
    event = await router.route("I want to buy a product")

    assert event == EventType.BUSINESS
    assert session.current_event_type == EventType.BUSINESS.value


@pytest.mark.asyncio
async def test_fallback_on_empty_input(db, analytics):
    """
    Empty or whitespace-only input → FALLBACK.
    """
    session = MockSessionState()

    router = EventRouter(db, session, analytics)
    event = await router.route("   ")

    assert event == EventType.FALLBACK
    assert session.current_event_type == EventType.FALLBACK.value


@pytest.mark.asyncio
async def test_commit_tracks_metadata_and_analytics(db, analytics):
    """
    _commit must:
    - set current_event_type
    - write metadata timestamp
    - track analytics event
    """
    session = MockSessionState()

    router = EventRouter(db, session, analytics)
    event = await router.route("help")

    assert "last_routed_at" in session.metadata
    assert isinstance(session.metadata["last_routed_at"], datetime)

    assert len(analytics.events) == 1
    name, payload = analytics.events[0]

    assert name == "event_routed"
    assert payload["event_type"] == EventType.SYSTEM.value
