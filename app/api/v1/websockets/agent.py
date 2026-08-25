import time
import asyncio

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

    # ACCEPT CONNECTION
    #await websocket.accept()

    # REGISTER CONNECTION
    await conn_agent_manager.connect(agent_id, websocket)

    # if not await _redis.has_client(ticket_id):
    #     await conn_agent_manager.send({
    #         "type": "system",
    #         "text": "⏳ Waiting for client to join..."
    #     })

    # LOAD TICKET
    ticket = await service.get_ticket_by_id(ticket_id)
    if not ticket:
        await websocket.send_json({
            "type": "system",
            "from": "system",
            "text": "❌ Ticket not found"
        })
        await conn_agent_manager.close(code=4404)
        return

    # CHECK CLIENT CONNECTION 
    conn = await conn_client_manager.is_connected(ticket.client_id)
    if not conn:
        await conn_agent_manager.send(agent_id=agent_id, message={
            "type": "system",
            "from": "system",
            "text": "⚠️ Client is not connected yet. Messages will be queued."
        })

    # HANDSHAKE MESSAGE
    await conn_agent_manager.send(agent_id=agent_id, message={
        "type": "system",
        "from": "system",
        "text": f"🔓 Connected to ticket {ticket_id}",
        "ticket_id": ticket_id,
        "client_id": ticket.client_id,
    })

    try:
        while True:
            payload = await websocket.receive_json()

            if payload.get("type") == "message":
                await conn_client_manager.send(
                    client_id=ticket.client_id,
                    message={
                        "type": "message",
                        "from": "agent",
                        "text": payload["text"],
                        "ticket_id": ticket_id
                    }
                )
                print(f"[BRIDGE] Agent→Client: {payload['text'][:50]}")

            elif payload.get("type") == "file":
                await conn_client_manager.send(
                    client_id=ticket.client_id,
                    message={
                        "type": "file",
                        "from": "agent",
                        "filename": payload.get("filename"),
                        "filetype": payload.get("filetype"),
                        "data": payload.get("data"),
                        "ticket_id": ticket_id
                    }
                )
                print(f"[BRIDGE] Agent→Client FILE: {payload.get('filename')}")

    except WebSocketDisconnect:
        print(f"[WS][AGENT] Disconnected agent={agent_id}") 
        await conn_agent_manager.disconnect(agent_id)

    except Exception:
        await conn_agent_manager.disconnect(agent_id)
        
    finally:
    # ✅ Clean up database session
        await db.close()
        
        
@router.websocket("/ws/agent/notifications/{agent_id}")
async def agent_notifications_ws(websocket: WebSocket, agent_id: str):
    """Global notification channel - receives new ticket broadcasts"""
    await conn_agent_manager.connect(f"notif_{agent_id}", websocket)
    try:
        while True:
            await asyncio.sleep(20)
            try:
                await websocket.send_json({"type": "ping"})
            except:
                break
    except WebSocketDisconnect:
        pass
    finally:
        await conn_agent_manager.disconnect(f"notif_{agent_id}")
