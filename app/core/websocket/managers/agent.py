from typing import Dict
from fastapi import WebSocket

class AgentConnectionManager:
    def __init__(self):
        self.active_agents: Dict[str, WebSocket] = {}
        
    async def connect(self, agent_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_agents[agent_id] = websocket

    def disconnect(self, agent_id: str):
        self.active_agents.pop(agent_id, None)

    async def send(self, agent_id: str, message: dict):
        ws = self.active_agents.get(agent_id)
        if ws:
            await ws.send_json(message)

    async def broadcast(self, message: dict):
        # Before:
        for client_id, ws in self.connections.items():
            await ws.send_json(payload)

        # After:
        for client_id, ws in list(self.connections.items()):  # iterate over a snapshot
            await ws.send_json(payload)

conn_manager = AgentConnectionManager()