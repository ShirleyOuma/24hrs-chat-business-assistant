        
import pytest
from unittest.mock import MagicMock, AsyncMock

from app.domains.bot_engine.workflow.executor import WorkflowExecutor
from app.domains.bot_engine.guard import GuardDecision
from app.domains.event_bus.schemas import SessionState


# ==================================================
# Fixtures
# ==================================================

@pytest.fixture
def guard():
    g = MagicMock()
    g.evaluate.return_value = GuardDecision.ALLOW
    return g


@pytest.fixture
def slot_engine():
    engine = MagicMock()
    engine.extract_single_value.return_value = "value"
    engine.get_slot_question.return_value = "Next slot?"
    return engine


@pytest.fixture
def websocket():
    return AsyncMock()


@pytest.fixture
def session_state():
    state = SessionState(
        session_id="test",
        language="en",
        history=[],
    )
    state.last_intent = "test_intent"
    state.pending_slots = []
    state.collected_slots = {}
    state.awaiting_confirmation = None
    return state


@pytest.fixture
def executor(slot_engine, guard):
    return WorkflowExecutor(slot_engine, guard)


# ==================================================
# Guard Behavior
# ==================================================

@pytest.mark.asyncio
async def test_guard_warn_stops_execution(executor, session_state, websocket, guard):
    guard.evaluate.return_value = GuardDecision.WARN

    await executor.execute("hi", session_state, "client", websocket)

    websocket.send.assert_called_once()


@pytest.mark.asyncio
async def test_guard_interrupt_resets_state(executor, session_state, websocket, guard):
    guard.evaluate.return_value = GuardDecision.INTERRUPT
    session_state.pending_slots = ["email"]

    await executor.execute("hi", session_state, "client", websocket)

    assert session_state.pending_slots == []
    websocket.send.assert_called_once()


@pytest.mark.asyncio
async def test_guard_escalate_handoff(executor, session_state, websocket, guard):
    guard.evaluate.return_value = GuardDecision.ESCALATE

    await executor.execute("help", session_state, "client", websocket)

    assert session_state.escalation_state == "requested"


# ==================================================
# Confirmation
# ==================================================

@pytest.mark.asyncio
async def test_confirmation_yes(executor, session_state, websocket):
    session_state.awaiting_confirmation = True

    await executor.execute("yes", session_state, "client", websocket)

    assert session_state.awaiting_confirmation is None


@pytest.mark.asyncio
async def test_confirmation_no(executor, session_state, websocket):
    session_state.awaiting_confirmation = True
    session_state.pending_slots = ["email"]

    await executor.execute("no", session_state, "client", websocket)

    assert session_state.pending_slots == []


# ==================================================
# Slot Collection
# ==================================================

@pytest.mark.asyncio
async def test_slot_success(executor, session_state, websocket):
    session_state.pending_slots = ["email"]

    await executor.execute("a@b.com", session_state, "client", websocket)

    assert session_state.collected_slots["email"] == "value"


@pytest.mark.asyncio
async def test_slot_failure_reprompts(executor, session_state, websocket, slot_engine):
    slot_engine.extract_single_value.return_value = None
    session_state.pending_slots = ["email"]

    await executor.execute("???", session_state, "client", websocket)

    websocket.send.assert_called_once()


# ==================================================
# Completion
# ==================================================

@pytest.mark.asyncio
async def test_workflow_completion(executor, session_state, websocket):
    await executor.execute("done", session_state, "client", websocket)

    websocket.send.assert_called_once()

