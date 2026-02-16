# UNIT TESTS — EventRouter
# 📁 bot_engine/intents_engine/events/router.py
from app.domains.bot_engine.intents_engine.system.registry import SystemIntentRegistry

# ✅ Test: confirmation always wins
def test_confirmation_priority():
    router = EventRouter()
    state = SessionState()
    state.awaiting_confirmation = "delete_account"

    event = router.route("yes", state)
    assert event == EventType.SYSTEM

# ✅ Test: escalation detection
def test_escalation_routing():
    router = EventRouter()
    state = SessionState()

    event = router.route("I want a human agent", state)
    assert event == EventType.ESCALATION

# ✅ Fallback execution
@pytest.mark.asyncio
async def test_fallback_execution():
    executor = SystemIntentsExecutor()
    state = SessionState()

    intent = SystemIntentRegistry().get_intent("fallback")
    response = await executor.execute(intent, state)

    assert response is not None