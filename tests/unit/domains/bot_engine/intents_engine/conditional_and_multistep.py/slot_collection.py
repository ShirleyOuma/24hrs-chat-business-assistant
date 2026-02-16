@pytest.mark.asyncio
async def test_slot_collection():
    state = SessionState()
    state.pending_slots = ["email"]

    executor = WorkflowExecutor()
    response = await executor.process("my email is a@b.com", state)

    assert state.collected_slots["email"] == "a@b.com"
    assert state.pending_slots == []
