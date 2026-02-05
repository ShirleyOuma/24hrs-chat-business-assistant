import time
import asyncio
import traceback

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

# -------------------------
# Websocket Manager
# -------------------------
from app.core.websocket.managers.client import conn_manager as conn_client_manager
from app.core.websocket.managers.agent import conn_manager as conn_agent_manager

# -------------------------
# Domain Handlers
# -------------------------
from app.domains.tickets.services import TicketService
from app.db.sessions import get_db
from app.domains.sessions.redis import RedisServices
from app.domains.analytics.services import AnalyticsManager 


# -------------------------
# Websocket session
# -------------------------
from app.core.websocket.state.session_loader import load_or_create_session
router = APIRouter()

# =========================================================
# AGENT WEBSOCKET ENDPOINT
# =========================================================
@router.websocket("/ws/ticket/agent/{ticket_id}/{agent_id}")
async def agent_ws(websocket: WebSocket, ticket_id: str, agent_id: str):
    """
        Agent-side WebSocket.

        Flow:
            1. Accept WS connection
            2. Validate ticket
            3. Register agent socket
            4. Send welcome message
            5. Bridge messages between agent <-> client

    """
    # DB session
    db_gen = get_db()
    db: AsyncSession = await anext(db_gen)

    service = TicketService(db)
    _redis = RedisServices(db)

    # 1️⃣ ACCEPT CONNECTION
    # await websocket.accept()

    # 1️⃣ REGISTER CONNECTION
    await conn_agent_manager.connect(agent_id, websocket)

    # if not await _redis.has_client(ticket_id):
    #     await conn_agent_manager.send({
    #         "type": "system",
    #         "text": "⏳ Waiting for client to join..."
    #     })

    # 2️⃣ LOAD TICKET
    ticket = await service.get_ticket_by_id(ticket_id)
    if not ticket:
        await websocket.send_json({
            "type": "system",
            "from": "system",
            "text": "❌ Ticket not found"
        })
        await conn_agent_manager.close(code=4404)
        return

    # 4️⃣ CHECK CLIENT CONNECTION 
    conn = await conn_client_manager.is_connected(ticket.client_id)
    if not conn:
        await conn_agent_manager.send(agent_id= agent_id, message={
            "type": "system",
            "text": "⚠️ Client is not connected yet. Please wait."
        })
        await conn_agent_manager.close(code=4409, agent_id=agent_id)
        return

    # 3️⃣ HANDSHAKE MESSAGE
    await conn_agent_manager.send(agent_id=agent_id, message={
        "type": "system",
        "from": "system",
        "text": "🟢 Connected to client chat {ticket_id}",
        "ticket_id": ticket_id,
        "client_id": ticket.client_id,
    })

    try:
        while True:
            payload = await websocket.receive_json()

            # Agent sends message
            if payload.get("type") == "message":

                # await service.touch(ticket_id)
                await conn_client_manager.send(
                    ticket.client_id,
                    ticket_id,
                    {
                        "type": "message",
                        "from": "agent",
                        "text": payload["text"],
                        "ticket_id": ticket_id,
                    }
                )

            # Resolve ticket
            elif payload.get("type") == "resolve":
                await service.resolve(ticket_id)

                await websocket.send_json({
                    "type": "system",
                    "from": "system",
                    "text": "✅ Ticket resolved"
                })

    except WebSocketDisconnect:
        print(f"[WS][AGENT] Disconnected agent={agent_id}")
        conn_agent_manager.disconnect(agent_id)

    except Exception:
        traceback.print_exc()
        conn_agent_manager.disconnect(agent_id)
