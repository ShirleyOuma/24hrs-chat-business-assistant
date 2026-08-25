# import redis.asyncio as redis
# import json
# import time
# from fastapi import WebSocket
# from typing import Dict, Optional

# from app.db.redis_cache.client import redis_client  # can be None or uninitialized

HEARTBEAT_TTL = 30  # seconds


# class AgentConnectionManager:
#     """
#     WebSocket agent manager using:
#     - local memory for active sockets
#     - Redis optionally for multi-server coordination if connected
#     """

#     def __init__(self):
#         self.active_agents: Dict[str, WebSocket] = {}

#     # -----------------------------
#     # Connect
#     # -----------------------------
#     async def connect(self, agent_id: str, websocket: WebSocket):
#         await websocket.accept()
#         self.active_agents[agent_id] = websocket

#         # Redis: mark agent as online if connected
#         if self.redis_available():
#             try:
#                 await redis_client.setex(f"ws:agent:{agent_id}", HEARTBEAT_TTL, time.time())
#             except Exception as e:
#                 print(f"[Redis] connect failed for agent {agent_id}: {e}")

#     # -----------------------------
#     # Disconnect
#     # -----------------------------
#     async def disconnect(self, agent_id: str):
#         self.active_agents.pop(agent_id, None)
#         if self.redis_available():
#             try:
#                 await redis_client.delete(f"ws:agent:{agent_id}")
#             except Exception as e:
#                 print(f"[Redis] disconnect failed for agent {agent_id}: {e}")

#     # -----------------------------
#     # Send to single agent
#     # -----------------------------
#     async def send(self, agent_id: str, message: dict):
#         ws = self.active_agents.get(agent_id)
#         if ws:
#             try:
#                 await ws.send_json(message)
#             except Exception:
#                 await self.disconnect(agent_id)
#         elif self.redis_available():
#             try:
#                 await redis_client.publish(f"channel:agent:{agent_id}", json.dumps(message))
#             except Exception as e:
#                 print(f"[Redis] publish failed for agent {agent_id}: {e}")

#     # -----------------------------
#     # Broadcast
#     # -----------------------------
#     async def broadcast(self, message: dict):
#         # Local sockets
#         for agent_id, ws in list(self.active_agents.items()):
#             try:
#                 await ws.send_json(message)
#             except Exception:
#                 await self.disconnect(agent_id)

#         # Redis for other servers
#         if self.redis_available():
#             try:
#                 await redis_client.publish("channel:agents", json.dumps(message))
#             except Exception as e:
#                 print(f"[Redis] broadcast publish failed: {e}")

#     # -----------------------------
#     # Heartbeat (keep-alive)
#     # -----------------------------
#     async def heartbeat(self, agent_id: str):
#         if agent_id in self.active_agents and self.redis_available():
#             try:
#                 await redis_client.setex(f"ws:agent:{agent_id}", HEARTBEAT_TTL, time.time())
#             except Exception as e:
#                 print(f"[Redis] heartbeat failed for agent {agent_id}: {e}")

#     # -----------------------------
#     # Check if agent is connected (any server)
#     # -----------------------------
#     async def is_connected(self, agent_id: str) -> bool:
#         # Local check
#         if agent_id in self.active_agents:
#             return True

#         # Redis check if available
#         if self.redis_available():
#             try:
#                 exists = await redis_client.exists(f"ws:agent:{agent_id}")
#                 return bool(exists)
#             except Exception as e:
#                 print(f"[Redis] is_connected check failed for {agent_id}: {e}")

#         return False

#     # -----------------------------
#     # Force close connection
#     # -----------------------------
#     async def close(self, code: int, agent_id: Optional[str] = None):
#         if agent_id:
#             ws = self.active_agents.get(agent_id)
#             if ws:
#                 await ws.close(code=code)
#             await self.disconnect(agent_id)
#         else:
#             for agent_id in list(self.active_agents.keys()):
#                 ws = self.active_agents.get(agent_id)
#                 if ws:
#                     await ws.close(code=code)
#                 await self.disconnect(agent_id)

#     # -----------------------------
#     # Redis availability check
#     # -----------------------------
#     def redis_available(self) -> bool:
#         """Check if redis_client is initialized and connected"""
#         return redis_client is not None and getattr(redis_client, "connection_pool", None) is not None


# # -----------------------
# # Singleton
# # -----------------------
# conn_manager = AgentConnectionManager()

import json
import time
import redis.asyncio as redis

from typing import Dict, Optional
from fastapi import WebSocket

from app.db.redis_cache.client import redis_client  # can be None or uninitialized

class AgentConnectionManager:
    def __init__(self):
        self.active_agents: Dict[str, WebSocket] = {}
        

    # -----------------------------
    # Connect
    # -----------------------------
    async def connect(self, agent_id: str, websocket: WebSocket):
        
        # Redis: mark agent as online if connected
        if self.redis_available():
            try:
                await redis_client.setex(f"ws:agent:{agent_id}", HEARTBEAT_TTL, int(time.time()))
            except Exception as e:
                print(f"[Redis] connect failed for agent {agent_id}: {e}")

        await websocket.accept()
        self.active_agents[agent_id] = websocket

    # -----------------------------
    # Disconnect
    # -----------------------------
    async def disconnect(self, agent_id: str):
        try:
            await redis_client.delete(f"ws:agent:{agent_id}")
        except Exception as e:
            print(f"[Redis] disconnect failed for agent {agent_id}: {e}")
            return False

        self.active_agents.pop(agent_id, None)
        return True

    # -----------------------------
    # Send to single agent
    # -----------------------------
    async def send(self, agent_id: str, message: dict):
        ws = self.active_agents.get(agent_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                await self.disconnect(agent_id)
        elif self.redis_available():
            try:
                await redis_client.publish(f"channel:agent:{agent_id}", json.dumps(message))
            except Exception as e:
                print(f"[Redis] publish failed for agent {agent_id}: {e}")

    # -----------------------------
    # Broadcast
    # -----------------------------
    async def broadcast(self, message: dict):
        # Local sockets
        for agent_id, ws in list(self.active_agents.items()):
            try:
                await ws.send_json(message)
            except Exception:
                await self.disconnect(agent_id)

        # Redis for other servers
        if self.redis_available():
            try:
                await redis_client.publish("channel:agents", json.dumps(message))
            except Exception as e:
                print(f"[Redis] broadcast publish failed: {e}")

    # -----------------------------
    # Heartbeat (keep-alive)
    # -----------------------------
    async def heartbeat(self, agent_id: str):
        if agent_id in self.active_agents and self.redis_available():
            try:
                await redis_client.setex(f"ws:agent:{agent_id}", HEARTBEAT_TTL, int(time.time()))
            except Exception as e:
                print(f"[Redis] heartbeat failed for agent {agent_id}: {e}")

    # -----------------------------
    # Check if agent is connected (any server)
    # -----------------------------
    async def is_connected(self, agent_id: str) -> bool:
        # Local check
        if agent_id in self.active_agents:
            return True

        # Redis check if available
        if self.redis_available():
            try:
                exists = await redis_client.exists(f"ws:agent:{agent_id}")
                return bool(exists)
            except Exception as e:
                print(f"[Redis] is_connected check failed for {agent_id}: {e}")

        return False

    # -----------------------------
    # Force close connection
    # -----------------------------
    async def close(self, code: int, agent_id: Optional[str] = None):
        if agent_id:
            ws = self.active_agents.get(agent_id)
            if ws:
                await ws.close(code=code)
            await self.disconnect(agent_id)
        else:
            for agent_id in list(self.active_agents.keys()):
                ws = self.active_agents.get(agent_id)
                if ws:
                    await ws.close(code=code)
                await self.disconnect(agent_id)
                
    # -----------------------------
    # Redis availability check
    # -----------------------------
    def redis_available(self) -> bool:
        """Check if redis_client is initialized and connected"""
        return redis_client is not None and getattr(redis_client, "connection_pool", None) is not None

conn_manager = AgentConnectionManager()
