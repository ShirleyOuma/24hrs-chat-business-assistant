# websocket/connection_manager.py
from fastapi import WebSocket
from typing import Dict

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.active_connections: dict[str, dict[str, WebSocket]] = {}
        # { client_id: { ticket_id: websocket } }

    def is_connected(self, client_id: str, ticket_id: str) -> bool:
        return (
            client_id in self.active_connections
            and ticket_id in self.active_connections[client_id]
        )

    async def connect(self, client_id: str, websocket: WebSocket):
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)

    async def send(self, client_id: str, message: str):
        ws = self.active_connections.get(client_id)
        if ws:
            await ws.send_text(message)

    async def send(self, client_id: str, message: str):
        ws = self.active_connections.get(client_id)
        if ws:
            await ws.send_text(message)

conn_manager = ConnectionManager()