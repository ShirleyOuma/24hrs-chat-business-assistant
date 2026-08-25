# websocket/router.py
import time
import json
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
# Handlers
# -------------------------
from app.db.sessions import get_db
from app.ai.llm.rag_llm import handle_rag_llm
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
@router.websocket("/ws/chat")
async def chat_ws(websocket: WebSocket):
    await websocket.accept()

    # DB session
    db_gen = get_db()
    db: AsyncSession = await anext(db_gen)

    analytics = AnalyticsManager(db)
    _redis = RedisServices(db)
    _ChatService = ChatService(db)
    _TicketService = TicketService(db=db)
    _language = LanguageLogic(db=db, analytics=analytics)
    _IntentLogic = IntentLogic(db=db, analytics=analytics)
    _HandoffLogic = HandoffLogic(db=db, analytics=analytics, ticket_services=TicketService)

    #  Replace with header / auth in production
    client_id = websocket.query_params.get("client_id", "1010101012")

    #  Register socket
    await ws_client_conn_manager.connect(client_id, websocket)

    #  Load session
    session_state = await load_or_create_session(
        client_id=client_id,
        sessions=sessions,
        websocket=ws_client_conn_manager,
    )

    rag_engine = RAGEngine()

    try:
        while True:
            user_input = await websocket.receive_text()
            try:
                try:
                    parsed = json.loads(user_input)
                    if parsed.get("type") == "file":
                        active_ticket = await _TicketService.get_active_ticket_for_client(client_id)
                        
                        # Save to DB
                        await _ChatService.save_attachment(
                            ticket_id=str(active_ticket.id) if active_ticket else "unknown",
                            client_id=client_id,
                            from_role="client",
                            filename=parsed.get("filename"),
                            filetype=parsed.get("filetype"),
                            data=parsed.get("data"),
                            caption=parsed.get("caption")
                        )

                        # Forward to agent if assigned
                        if active_ticket and active_ticket.assigned_to:
                            await ws_agent_conn_manager.send(
                                agent_id=active_ticket.assigned_to,
                                message={
                                    "type": "file",
                                    "from": "client",
                                    "filename": parsed.get("filename"),
                                    "filetype": parsed.get("filetype"),
                                    "data": parsed.get("data"),
                                    "caption": parsed.get("caption"),
                                    "ticket_id": str(active_ticket.id),
                                    "client_id": client_id
                                }
                            )
                        continue
                except:
                    pass
                
                active_ticket = await _TicketService.get_active_ticket_for_client(client_id)
                
                if active_ticket and active_ticket.assigned_to:
                    await ws_agent_conn_manager.send(
                        agent_id=str(active_ticket.assigned_to),
                        message={
                            "type": "message",
                            "from": "client",
                            "text": user_input,
                            "ticket_id": str(active_ticket.id),
                            "client_id": client_id
                        }
                    )
                    print(f"[BRIDGE] → Agent: {user_input[:50]}")
                    
                    continue  
                    
            except Exception as e:
                print(f"[BRIDGE] Error checking ticket: {e}") 
            now = time.time()
            session_state.last_active_at = now
            
            print(f"[WS] user input: {user_input}")

            # ---------------------------------
            # 1️⃣ Language selection
            # ---------------------------------
            if not session_state.language:
                session_state.language = "en"
            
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
            session_state.last_user_input = user_input 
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
            await _redis.save_session(client_id, session_state.to_dict())

            
            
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
        await ws_client_conn_manager.disconnect(client_id)
        
        print(f"[WS] Client disconnected: {client_id}")

    except Exception:
        print("[WS] WebSocket error:")
        traceback.print_exc()

    finally:
        sessions.pop(client_id, None)
        