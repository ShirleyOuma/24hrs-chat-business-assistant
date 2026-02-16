# websocket/connection_manager.py
import json
import time
from datetime import datetime, timezone
import redis.asyncio as redis

from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Optional, Any

from .types import SystemMessageType
from app.db.redis_cache.client import redis_client

redis_client: Optional[redis.Redis] = None

try:
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)
    if not redis_client.ping():
        print("[Redis] Warning: Redis ping failed, using local memory only")
        redis_client = None
except Exception as e:
    print(f"[Redis] Could not connect: {e}")
    redis_client = None


class ConnectionManager:
    """
    Redis-aware client connection manager:
    - Tracks multiple tickets per client
    - Heartbeat for stale sockets
    - Multi-server support (optional Redis)
    """

    def __init__(self):
        # client_id -> {ticket_id -> websocket}, ticket_id can be None
        self.active_connections: Dict[str, Dict[Optional[str], WebSocket]] = {}

    # -----------------------------
    # Connect
    # -----------------------------
    async def connect(self, client_id: str, websocket: WebSocket):
        try:
            await websocket.accept()
            self.active_connections.setdefault(client_id, {})
            self.active_connections[client_id] = websocket

        except Exception as e:
            print(f"[CONN_CLIENT] ERROR: ConnectionManager connect() failed: {e}")


    # -----------------------------
    # Disconnect
    # -----------------------------
    async def disconnect(self, client_id: str):
        try:
            self.active_connections.pop(client_id, None)

            if self.redis_available():
                await redis_client.delete(f"ws:client:{client_id}")
                return 

        except Exception as e:
            print(f"[CONN_CLIENT] ERROR: ConnectionManager disconnect() failed: {e}")

        return 

    # -----------------------------
    # Check if connected
    # -----------------------------
    async def is_connected(self, client_id: str) -> bool:
        if self.redis_available() and ticket_id:
            try:
                exists = await redis_client.exists(f"ws:client:{client_id}")
                return bool(exists)
            except Exception:
                print(f"[CONN_CLIENT] ERROR: ConnectionManager is_connected failed: {e}")
                return False
        return False

    # -----------------------------
    # Send message to a specific ticket
    # -----------------------------
    async def send(self, client_id: str, message: dict):
        try:
            ws = self.active_connections.get(client_id)

            if ws:
                print(f"[WS SEND] client={client_id} message={message}")
                await ws.send_json(message)

            if self.redis_available():
                try:
                    await redis_client.publish(
                        f"channel:client:{client_id}",
                        json.dumps(message)
                    )
                    print(f"[REDIS PUBLISH] client={client_id}")
                except Exception as e:
                    print(f"[REDIS ERROR] publish failed: {e}")
            
                return  

            else:
                print(f"[SEND WARNING] No WS and Redis unavailable for {client_id}")

        except Exception as e:
            print(f"[CONN_CLIENT] ERROR send failed: {e}")

            
    async def receive(self, client_id: str) -> str:
        ws = self.active_connections.get(client_id)

        if not ws:
            raise RuntimeError("WebSocket not found")

        try:
            message = await ws.receive_text()
            return message

        except WebSocketDisconnect:
            await self.disconnect(client_id)
            raise

        except Exception as e:
            print(f"[CONN_CLIENT] receive failed: {e}")
            raise

    # -------------------------------
    # System Message Sender
    # -------------------------------
    async def send_system_message(
        self,
        client_id: str,
        message: str,
        message_type: SystemMessageType = SystemMessageType.INFO,
        metadata: Optional[Dict[str, Any]] = None,
        ):
            """
            Send structured system message to client.
            """

            payload = {
                "event": "system_message",
                "type": message_type.value,
                "message": message,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "metadata": metadata or {},
            }

            # # Track in history
            # self.track_event(
            #     event_type="system_message",
            #     details=payload
            # )

            # Send via websocket
            await conn_manager.send(
                client_id=client_id,
                message=payload
            )


    # -----------------------------
    # Broadcast to all tickets of a client
    # -----------------------------
    async def broadcast(self, client_id: str, message: dict):
        for ticket_id, ws in list(self.active_connections.get(client_id, {}).items()):
            try:
                await ws.send_json(message)
            except Exception:
                await self.disconnect(client_id, ticket_id)

        if self.redis_available():
            try:
                await redis_client.publish(f"channel:client:{client_id}", json.dumps(message))
            except Exception as e:
                print(f"[CONN_CLIENT] ConnectionManager broadcast failed: {e}")

    # -----------------------------
    # Heartbeat
    # -----------------------------
    async def heartbeat(self, client_id: str, ticket_id: Optional[str] = None):
        if ticket_id in self.active_connections.get(client_id, {}):
            if self.redis_available() and ticket_id:
                try:
                    await redis_client.setex(f"ws:client:{client_id}:{ticket_id}", HEARTBEAT_TTL, time.time())
                except Exception as e:
                    print(f"[CONN_CLIENT] ERROR: ConnectionManager heartbeat failed: {e}")

    # -----------------------------
    # Close connection
    # -----------------------------
    async def close(self, code: int, client_id: Optional[str] = None, ticket_id: Optional[str] = None):
        if client_id and ticket_id:
            ws = self.active_connections.get(client_id, {}).get(ticket_id)
            if ws:
                await ws.close(code=code)
            await self.disconnect(client_id, ticket_id)
        elif client_id:
            for t_id in list(self.active_connections.get(client_id, {})):
                await self.close(code, client_id, t_id)
        else:
            for c_id in list(self.active_connections.keys()):
                await self.close(code, c_id)

    # -----------------------------
    # Check Redis availability
    # -----------------------------
    def redis_available(self) -> bool:
        return redis_client is not None and getattr(redis_client, "connection_pool", None) is not None


# -----------------------
# Singleton instance
# -----------------------
conn_manager = ConnectionManager()


# # websocket/connection_manager.py
# from fastapi import WebSocket
# from typing import Dict

# class ConnectionManager:
#     def __init__(self):
#         self.active_connections: Dict[str, WebSocket] = {}
#         self.active_connections: dict[str, dict[str, WebSocket]] = {}
#         # { client_id: { ticket_id: websocket } }

#     def is_connected(self, client_id: str, ticket_id: str) -> bool:
#         return (
#             client_id in self.active_connections
#             and ticket_id in self.active_connections[client_id]
#         )

#     async def connect(self, client_id: str, websocket: WebSocket):
#         self.active_connections[client_id] = websocket

#     def disconnect(self, client_id: str):
#         self.active_connections.pop(client_id, None)

#     async def send(self, client_id: str, message: str):
#         ws = self.active_connections.get(client_id)
#         if ws:
#             await ws.send_text(message)

#     async def send(self, client_id: str, message: str):
#         ws = self.active_connections.get(client_id)
#         if ws:
#             await ws.send_text(message)

# conn_manager = ConnectionManager()