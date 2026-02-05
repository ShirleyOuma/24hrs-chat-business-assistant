# websocket/router.py
import time
import traceback
from typing import Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

# -------------------------
# Session & State
# -------------------------
from app.domains.chat.schemas import SessionState as ChatSessionState
from app.domains.sessions.redis import RedisServices

# -------------------------
# Constants/Settings
# -------------------------
from app.core.settings import settings

# -------------------------
# Websocket Manager
# -------------------------
from app.core.websocket.managers.client import conn_manager as ws_client_conn_manager
from app.core.websocket.managers.agent import conn_manager as ws_agent_conn_manager


# -------------------------
# Core Handlers
# -------------------------
from app.db.sessions import get_db

# -------------------------
# ai Handlers
# -------------------------
from app.ai.llm.rag_llm import handle_rag_llm

# -------------------------
# Domain Handlers
# -------------------------
from app.domains.chat.services import ChatService
from app.domains.bot_engine.intent import IntentLogic, SlotsLogic
from app.domains.tickets.services import TicketService
from app.domains.bot_engine.handoff import HandoffLogic
from app.domains.bot_engine.linguistics import LanguageLogic


# -------------------------
# Websocket session
# -------------------------
from app.core.websocket.state.session_loader import load_or_create_session

# -------------------------
# RAG Engine
# -------------------------
from app.core.rag.engine import RAGEngine

# -------------------------
# Analytics
# -------------------------
from app.domains.analytics.services import AnalyticsManager 

# -------------------------
# Router setup
# -------------------------
router = APIRouter()
sessions: Dict[str, ChatSessionState] = {}


# ==========================================================
# WebSocket Chat Endpoint
# ==========================================================
@router.websocket("/ws/chat/{client_id}")
async def chat_ws(WS: WebSocket, client_id):

    # 🔹 Register socket
    await ws_client_conn_manager.connect(client_id=client_id, websocket=WS)

    # DB session
    db_gen = get_db()
    db: AsyncSession = await anext(db_gen)

    analytics = AnalyticsManager(db)
    _redis = RedisServices(db)
    _ChatService = ChatService(db)
    _TicketService = TicketService(db=db)
    _language = LanguageLogic(db=db, analytics=analytics)
    _IntentLogic = IntentLogic(db=db, analytics=analytics)
    _HandoffLogic = HandoffLogic(db=db)

    # 🔹 Load session
    session_state = await load_or_create_session(
        client_id=client_id,
        sessions=sessions,
        websocket=ws_client_conn_manager,
    )
    
    rag_engine = RAGEngine()

    try:
        while True:

            user_input = await ws_client_conn_manager.receive(client_id=client_id)

            if not user_input:
                await asyncio.sleep(0)  # yield control
                continue
            
            now = time.time()
            session_state.last_active_at = now
            
            print(f"[WS] user input: {user_input}")

            # ---------------------------------
            # 1️⃣ Language selection
            # ---------------------------------
            if not session_state.language:
                session_state.language = await _language.detect_language(
                    user_input=user_input,
                    session_state=session_state,
                    websocket=ws_client_conn_manager,
                    client_id=client_id,
                )
                # continue
            
            print(f"[WS] Session: Language {session_state.language}")

            # ---------------------------------
            # 2️⃣ Intent timeout
            # ---------------------------------
            if (
                session_state.last_intent
                and now - session_state.last_active_at > settings.INTENT_TIMEOUT
            ):
                session_state.reset()

            # ---------------------------------
            # 3️⃣ Slot continuation
            # ---------------------------------
            # if session_state.current_slot:
            #     intent, confidence, slots = await _IntentLogic.detect_and_prepare_intent(
            #         user_input=user_input,
            #         session_state=session_state,
            #         language=session_state.language
            #     )
            #     continue
            # print(f"[WS] Slots: {session_state.current_slot}")

            # ---------------------------------
            # 4️⃣ Detect intent
            #    Process User Input
            # ---------------------------------
            await _ChatService.handles_reply(
                client_id=client_id,
                user_text=user_input,
                session_state=session_state,
                language=session_state.language,
                WebSocket=ws_client_conn_manager
            )

            # ---------------------------------
            # 3️⃣ Update Session
            # ---------------------------------
            # await _redis.save_session(client_id, session_state.to_dict())

            
            
            # print(f"[WS] Intent: {intent, confidence, slots}")

            # ---------------------------------
            # 7️⃣ RAG + LLM
            # ---------------------------------
            # await handle_rag_llm(
            #     user_input=user_input,
            #     session_state=session_state,
            #     client_id=client_id,
            #     websocket=websocket,
            #     rag_engine=rag_engine,
            # )

    except WebSocketDisconnect:
        traceback.print_exc()

        await ws_client_conn_manager.disconnect(client_id)
        print(f"[WS] Client disconnected: {client_id}")

    except Exception:
        print("[WS] ERROR")
        traceback.print_exc()

    finally:
        sessions.pop(client_id, None)
        