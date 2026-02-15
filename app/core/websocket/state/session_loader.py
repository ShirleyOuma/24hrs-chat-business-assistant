from app.domains.chat.schemas import SessionState
from app.domains.sessions.redis import RedisServices
from app.db.sessions import get_db
from app.domains.chat.schemas import SessionState, ConversationStage

from uuid import UUID

async def load_or_create_session(client_id: str, sessions, websocket):

    db = get_db()
    redis = RedisServices(db=db)
    session_state = sessions.get(client_id) or SessionState()

    stored = await redis.load_session(client_id)
  
    if stored:
        session_state.restore(stored)
        
        # Reset conversation stage for new connection
        # Keep language preference but reset flow state
        session_state.conversation_stage = ConversationStage.GENERAL
        session_state.fallback_count = 0
        session_state.captured_name = None
        session_state.captured_email = None
        session_state.captured_phone = None
        session_state.additional_notes = None
        session_state.inquiry_topic = None
        session_state.awaiting_handoff_confirmation = False
        
        await websocket.send(client_id, "🔄 Welcome back! Continuing your conversation.")
    else:
        await websocket.send(client_id,
            (
                "👋 Hi! I'm your AI Business Assistant. I am here to help. "
                "If I can't, I'll transfer you to a Customer Support Agent.\n"
            )
            
            # f"Please select your language: {language_menu}"

        )

    sessions[client_id] = session_state
    return session_state
    