# websocket/ticket_manager.py
from typing import Dict, List
from fastapi import WebSocket
from pydantic import BaseModel

class TicketStatusUpdate(BaseModel):
    ticket_id: str
    status: str
    agent_name: str | None = None
    message: str | None = None

class WS_conn_tickets:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, client_id: str, websocket: WebSocket):
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)

    async def send_update(self, client_id: str, update: TicketStatusUpdate):
        ws = self.active_connections.get(client_id)
        if ws:
            await ws.send_json(update.dict())

    async def broadcast_update(self, update: TicketStatusUpdate):
        for ws in self.active_connections.values():
            await ws.send_json(update.dict())

conn_manager_tickets = WS_conn_tickets()
