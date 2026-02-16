"""
Unit Tests: EventRouter
======================

This module tests the rule-based EventRouter.

Goals:
------
✔ Deterministic behavior (no ML / LLM / DB calls)
✔ Validate routing priority order
✔ Ensure SessionState is updated correctly
✔ Ensure analytics tracking is invoked when enabled
✔ Async-safe and isolated

Event Priority Order:
---------------------
1. Confirmation
2. Escalation
3. Workflow
4. Control
5. System
6. Business
7. Fallback

pytest tests/unit/domains/event_bus/services.py -v

"""

import pytest
from datetime import datetime

# -----------------------------
# Imports under test
# -----------------------------
from app.domains.event_bus.events import EventRouter, EventType


# -----------------------------
# Mock SessionState
# -----------------------------
class MockSessionState:
    """
    Minimal SessionState mock required for EventRouter.
    """

    def __init__(
        self,
        awaiting_confirmation=False,
        workflow_step=None,
        client_id="test-client",
    ):
        self.awaiting_confirmation = awaiting_confirmation
        self.workflow_step = workflow_step
        self.client_id = client_id
        self.current_event_type = None
        self.metadata = {}


# -----------------------------
# Mock Analytics Manager
# -----------------------------
class MockAnalyticsManager:
    """
    Captures analytics events without external side effects.
    """

    def __init__(self):
        self.events = []

    def track_event(self, name: str, payload: dict):
        self.events.append({"name": name, "payload": payload})


# -----------------------------
# Fixtures
# -----------------------------
@pytest.fixture
def db():
    """
    Dummy async DB fixture.
    EventRouter never touches DB directly.
    """
    return None


@pytest.fixture
def analytics():
    return MockAnalyticsManager()


# -----------------------------
# TESTS
# -----------------------------

@pytest.mark.asyncio
async def test_confirmation_always_wins(db, analytics):
    """
    If awaiting_confirmation is True,
    ALL input must route to SYSTEM.
    """
    session = MockSessionState(awaiting_confirmation=True)
    router = EventRouter(db, session, analytics)

    event = await router.route("I want a human")

    assert event == EventType.SYSTEM
    assert session.current_event_type == EventType.SYSTEM.value
    assert "last_routed_at" in session.metadata
    assert analytics.events[0]["name"] == "event_routed"


@pytest.mark.asyncio
async def test_escalation_request(db):
    """
    Explicit human / agent requests must route to ESCALATION.
    """
    session = MockSessionState()
    router = EventRouter(db, session)

    event = await router.route("I want to talk to a human agent")

    assert event == EventType.ESCALATION
    assert session.current_event_type == EventType.ESCALATION.value


@pytest.mark.asyncio
async def test_workflow_in_progress(db):
    """
    If a workflow step is active,
    routing must go to WORKFLOW.
    """
    session = MockSessionState(workflow_step="step_2")
    router = EventRouter(db, session)

    event = await router.route("next")

    assert event == EventType.WORKFLOW
    assert session.current_event_type == EventType.WORKFLOW.value


@pytest.mark.asyncio
async def test_control_command(db):
    """
    Control commands like cancel / restart
    must route to CONTROL.
    """
    session = MockSessionState()
    router = EventRouter(db, session)

    event = await router.route("cancel")

    assert event == EventType.CONTROL
    assert session.current_event_type == EventType.CONTROL.value


@pytest.mark.asyncio
async def test_system_message(db):
    """
    Greetings, help, or language changes
    must route to SYSTEM.
    """
    session = MockSessionState()
    router = EventRouter(db, session)

    event = await router.route("hello there")

    assert event == EventType.SYSTEM
    assert session.current_event_type == EventType.SYSTEM.value


@pytest.mark.asyncio
async def test_business_default(db):
    """
    Any non-empty input that doesn't match
    higher-priority rules becomes BUSINESS.
    """
    session = MockSessionState()
    router = EventRouter(db, session)

    event = await router.route("I want to open a support ticket")

    assert event == EventType.BUSINESS
    assert session.current_event_type == EventType.BUSINESS.value


@pytest.mark.asyncio
async def test_fallback_on_empty_input(db):
    """
    Empty input should route to FALLBACK.
    """
    session = MockSessionState()
    router = EventRouter(db, session)

    event = await router.route("   ")

    assert event == EventType.FALLBACK
    assert session.current_event_type == EventType.FALLBACK.value


@pytest.mark.asyncio
async def test_analytics_payload_shape(db, analytics):
    """
    Validate analytics payload integrity.
    """
    session = MockSessionState(workflow_step="step_1")
    router = EventRouter(db, session, analytics)

    await router.route("hello")

    event = analytics.events[0]

    assert event["name"] == "event_routed"
    assert event["payload"]["client_id"] == "test-client"
    assert event["payload"]["event_type"] ==  EventType.WORKFLOW.value
    assert event["payload"]["workflow_step"] == "step_1"
    assert event["payload"]["awaiting_confirmation"] is False
