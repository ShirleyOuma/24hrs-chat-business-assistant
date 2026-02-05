import traceback

from app.core.rag.utils import build_rag_query
# from app.domains.chat.services import process_reply

from app.db.sessions import get_db
from app.domains.chat.services import ChatService

# -------------------------
# Analytics
# -------------------------
from app.domains.analytics.services import AnalyticsManager 

async def handle_rag_llm(
    user_input,
    session_state,
    client_id,
    websocket,
    rag_engine,
):
    try:
        
        print(f"[RAG LLM] handler initiated.")

        _db = get_db()
        # Init Analytics Manager 
        # analytics = AnalyticsManager(db=_db)
        
        chatServices = ChatService(db=_db)

        rag_query = build_rag_query(
            intent=session_state.last_intent,
            slots=session_state.collected_slots
        )
        print(f"[RAG LLM] rag_query: {rag_query}")

        rag_context = rag_engine.retrieve(rag_query, 3)
        print(f"[RAG LLM] rag_context: {rag_context}")

        response = await chatServices.process_reply(
            user_text=user_input,
            language=session_state.language,
            session_id=client_id,
            session_state=session_state,
            slot_summary=session_state.collected_slots,
            memory=session_state.memory,
            rag_context=rag_context
        )
        print(f"[RAG LLM] Response: {response}")

        await websocket.send(response)
        session_state.memory["last_user_message"] = user_input
        session_state.memory["last_bot_message"] = response
        
        print("[RAG LLM] handler initiated.")

        # --------- Log user message ---------
        # analytics.log_message(client_id, "user", user_input)
        # analytics.log_rag_query(client_id, user_input, [rag_context], success=bool(rag_context))
    except Exception as e:
        traceback.print_exc()
        raise e

    
