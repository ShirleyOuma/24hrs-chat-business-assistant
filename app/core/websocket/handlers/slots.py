from sessions.redis_store import save_session

async def handle_slot_continuation(
    user_input,
    session_state,
    websocket,
    client_id,
):
    session_state.collected_slots[session_state.current_slot] = user_input

    if session_state.pending_slots:
        next_slot = session_state.pending_slots.pop(0)
        session_state.current_slot = next_slot
        await websocket.send_text(
            session_state.intent_slots[next_slot]["question"]
        )
        save_session(client_id, session_state.to_dict())
        return True

    return False
