# websocket/router.py
import time
import traceback
from typing import Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

# -------------------------
# Session & State
# -------------------------
from app.domains.event_bus.session import SessionState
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
from app.domains.tickets.services import TicketService
from app.domains.bot_engine.linguistics import LanguageLogic


# -------------------------
# Websocket session
# -------------------------
from app.domains.event_bus.session import SessionState
from app.core.websocket.state.session_loader import load_or_create_session
from app.core.session_state_manager.main import SessionStateManager
from app.core.session_state_manager.state_storage.in_memory.main import InMemoryStateStorage

# -------------------------
# Routing Rules
# -------------------------
from app.domains.bot_engine.orchestrator import ConversationOrchestrator

# -------------------------
# Analytics
# -------------------------
from app.domains.analytics.services import AnalyticsManager 


# -------------------------
# Router setup
# -------------------------
router = APIRouter()
sessions: Dict[str, SessionState] = {}


# ==========================================================
# WebSocket Chat Endpoint
# ==========================================================
@router.websocket("/ws/chat/{client_id}")
async def chat_ws(WS: WebSocket, client_id):

    # 🔹 Register socket
    await ws_client_conn_manager.connect(client_id=client_id, websocket=WS)

    # 🔹 DB session
    db_gen = get_db()
    db: AsyncSession = await anext(db_gen)

    # 🔹 Analytics and Tracking Services.
    analytics = AnalyticsManager(db)

    
    session_manager = SessionStateManager(storage=InMemoryStateStorage())

    # 🔹 SESSION STATE MANAGER: Create/Load session 
    session_state = await session_manager.load(client_id)

    # 🔹 Message Orchestrator
    orchestrator = ConversationOrchestrator(
            db=db,
            session_state=session_state,
            ws_client= ws_client_conn_manager, 
            ws_agent= ws_agent_conn_manager
        )


    # # 🔹 Routing rule registry
    # registry = RoutingRuleRegistry([
    #     ConfirmationRule(),
    #     EscalationRule(),
    #     WorkflowRule(),
    #     ControlRule(),
    #     SystemMessageRule(),
    #     BusinessRule(),
    # ])

    # # 🔹 Analytics and Tracking Services.
    # _eventRouter = EventRouter(session = session_state, rule_registry=registry)

    try:
        while True:

            user_input = await ws_client_conn_manager.receive(client_id=session_state.client_id)

            if not user_input:
                await asyncio.sleep(0)  # yield control
                continue
            
            now = time.time()
            session_state.last_updated_at = now

            # await _eventRouter.route(user_input)
            await orchestrator.handleMessage(message=user_input, session_state=session_state)

    except WebSocketDisconnect:
        
        traceback.print_exc()

        await ws_client_conn_manager.disconnect(client_id)
        print(f"[WS] Client disconnected: {client_id}")

    except Exception:
        print("[WS] ERROR")
        traceback.print_exc()

    finally:
        sessions.pop(client_id, None)
        