"""
Unit tests for the SessionStateManager and ConversationState workflow.

This test suite verifies:
1. Creating new sessions with defaults.
2. Restoring existing sessions and updating workflow.
3. TTL (time-to-live) expiration behavior creating new sessions.
4. Slot clearing when TTL expires.

Dependencies:
- pytest
- asyncio
- InMemoryStateStorage from your session_state_manager implementation.

pytest tests/unit/domains/bot_engine/intents_engine/session_state_manager/crud.py -v

"""
import pytest
import asyncio

from datetime import timedelta
from typing import Optional

from app.domains.bot_engine.intents_engine.session_state_manager.main import SessionStateManager
from app.domains.bot_engine.intents_engine.session_state_manager.state_storage.in_memory.main import InMemoryStateStorage


@pytest.mark.asyncio
async def test_create_new_session():
    manager = SessionStateManager(storage=InMemoryStateStorage())

    # Load a new session (auto-creates if missing)
    state = await manager.load("client_123")

    # Initially, defaults are set
    assert state.session_id == "client_123"
    assert state.workflow_step is None
    assert state.slots == {}
    assert state.confirmation_state is None

    # Mutate and save
    state.workflow_step = "collect_email"
    state.slots["email"] = "user@example.com"
    await manager.save(state)

    # Reload and verify persistence
    restored = await manager.load("client_123")
    assert restored.workflow_step == "collect_email"
    assert restored.slots["email"] == "user@example.com"


@pytest.mark.asyncio
async def test_restore_existing_session():
    storage = InMemoryStateStorage()
    manager = SessionStateManager(storage=storage)

    # Create session and save workflow
    state = await manager.load("client_123")
    state.workflow_step = "collect_email"
    await manager.save(state)

    # Load again → should restore previous workflow
    restored = await manager.load("client_123")
    assert restored.workflow_step == "collect_email"

    # Update workflow step and save
    restored.workflow_step = "confirm_email"
    await manager.save(restored)

    # Load again → check updated workflow
    updated = await manager.load("client_123")
    assert updated.workflow_step == "confirm_email"


@pytest.mark.asyncio
async def test_ttl_expiry_creates_new_session(monkeypatch):
    storage = InMemoryStateStorage()
    manager = SessionStateManager(storage=storage)

    # Create a session and save with very short TTL
    state = await manager.load("client_123")
    state.workflow_step = "collect_email"

    # Monkeypatch TTL policy for testing
    from app.domains.bot_engine.intents_engine.session_state_manager.policy import SESSION_TTL_POLICY
    monkeypatch.setitem(SESSION_TTL_POLICY, "active", 1)  # 1 second TTL
    await manager.save(state, context="active")

    # Wait for TTL to expire
    await asyncio.sleep(1.1)

    # Load again → should get a fresh session
    fresh = await manager.load("client_123")
    assert fresh.workflow_step is None
    assert fresh.slots == {}


@pytest.mark.asyncio
async def test_ttl_clears_slots(monkeypatch):
    storage = InMemoryStateStorage()
    manager = SessionStateManager(storage=storage)

    # Create session with a slot
    state = await manager.load("client_123")
    state.slots["email"] = "user@example.com"

    # Set very short TTL
    from app.domains.bot_engine.intents_engine.session_state_manager.policy import SESSION_TTL_POLICY
    monkeypatch.setitem(SESSION_TTL_POLICY, "active", 1)
    await manager.save(state, context="active")

    # Immediately load → still present
    restored = await manager.load("client_123")
    assert restored.slots["email"] == "user@example.com"

    # Wait for TTL to expire
    await asyncio.sleep(1.1)

    # Load again → slots cleared due to new session
    fresh = await manager.load("client_123")
    assert fresh.slots == {}
