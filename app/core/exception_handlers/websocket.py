# Example: 
# app/core/websocket/managers/client.py
# from app.core.exceptions.ws_handler import safe_ws_operation

# class ConnectionManager:
#     # ... existing code ...

#     async def send(self, client_id: str, message: dict):
#         ws = self.active_connections.get(client_id)
#         if ws:
#             # Safe send
#             await safe_ws_operation(ws, ws.send_json, message)

#     async def receive(self, client_id: str):
#         ws = self.active_connections.get(client_id)
#         if ws:
#             # Safe receive
#             return await safe_ws_operation(ws, ws.receive_text)
#         return None


# EXAMPLE:
# @router.websocket("/ws/chat/{client_id}")
# async def chat_ws(WS: WebSocket, client_id):
#     await ws_client_conn_manager.connect(client_id=client_id, websocket=WS)

#     try:
#         while True:
#             # Safe receive
#             user_input = await ws_client_conn_manager.receive(client_id)
#             if not user_input:
#                 continue

#             # ... handle user_input ...
            
#             # Safe send example:
#             await ws_client_conn_manager.send(
#                 client_id,
#                 {"message": f"Received: {user_input}"}
#             )

#     except WebSocketDisconnect:
#         await ws_client_conn_manager.disconnect(client_id)
#         print(f"[WS] Client disconnected: {client_id}")


# app/core/exceptions/ws_handler.py
from app.core.exceptions.handler import ChatBotExceptionHandler
from fastapi import WebSocket
import traceback
import logging

logger = logging.getLogger("chatbot_ws_exceptions")
logging.basicConfig(level=logging.INFO)

async def safe_ws_operation(ws: WebSocket, coro, *args, **kwargs):
    """
    Safely execute a websocket coroutine (send/receive) with full exception handling.
    Logs all errors and closes the connection if needed.
    
    Args:
        ws (WebSocket): The active WebSocket connection
        coro: Coroutine to run (e.g., ws.send_json, ws.receive_text)
        *args, **kwargs: Arguments for the coroutine
    
    Returns:
        Result of the coroutine if successful, else None
    """
    try:
        return await coro(*args, **kwargs)
    except Exception as exc:
        # Log using main exception handler
        await ChatBotExceptionHandler.handle_exception(ws, exc)
        logger.error(f"[WS ERROR] {str(exc)}")
        logger.debug(traceback.format_exc())
        # Optionally close the WS connection safely
        try:
            await ws.close(code=1011, reason="Internal Server Error")
        except:
            pass
        return None
