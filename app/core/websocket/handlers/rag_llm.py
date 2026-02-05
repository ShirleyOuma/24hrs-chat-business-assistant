from rag.utils import build_rag_query
from services.chat import process_reply
from services.analytics.main import AnalyticsManager 

# -------------------------
# Analytics
# -------------------------
from services.analytics.main import AnalyticsManager 
analytics = AnalyticsManager()

async def handle_rag_llm(
    user_input,
    session_state,
    client_id,
    websocket,
    rag_engine,
):
    rag_query = build_rag_query(
        intent=session_state.last_intent,
        slots=session_state.collected_slots
    )

    rag_context = rag_engine.retrieve(rag_query, 3)

    response = process_reply(
        user_text=user_input,
        language=session_state.language,
        session_id=client_id,
        session_state=session_state,
        slot_summary=session_state.collected_slots,
        memory=session_state.memory,
        rag_context=rag_context
    )

    await websocket.send_text(response)
    session_state.memory["last_user_message"] = user_input
    session_state.memory["last_bot_message"] = response

    # --------- Log user message ---------
    analytics.log_message(client_id, "user", user_input)
    analytics.log_rag_query(client_id, user_input, [rag_context], success=bool(rag_context))

    
