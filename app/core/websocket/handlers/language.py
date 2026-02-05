from sessions.redis_store import save_session

async def handle_language_selection(user_input, session_state, websocket, client_id, language_map, menu):
    lang = language_map.get(user_input.strip())
    if not lang:
        await websocket.send_text("❌ Invalid selection. " + menu)
        return False

    session_state.language = lang
    await websocket.send_text(f"✅ Language set to {lang.upper()}. How can I help you today?")
    save_session(client_id, session_state.to_dict())
    return True
