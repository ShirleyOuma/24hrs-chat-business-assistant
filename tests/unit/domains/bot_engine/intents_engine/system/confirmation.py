# CONFIRMATION FLOW TEST
# 📁 system/confirmation.py

# ✅ Yes resolves confirmation
@pytest.mark.asyncio
async def test_confirmation_yes():
    state = SessionState()
    state.awaiting_confirmation = "delete_account"

    logic = ConfirmationLogic()
    result = await logic.handle("yes", state)

    assert result == "confirmed"
    assert state.awaiting_confirmation is None