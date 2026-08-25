import asyncio
import websockets
import json

async def test():
    uri = "ws://localhost:8000/chatbot/api/v1/ws/chat"
    async with websockets.connect(uri) as ws:
        msg = await ws.recv()
        print("WELCOME:", repr(msg))
        
        await ws.send("Hi can i speak to an agent")
        
        msg2 = await ws.recv()
        print("RESPONSE:", repr(msg2))

asyncio.run(test())