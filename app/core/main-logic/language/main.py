from dataclasses import dataclass
from typing import Optional, Dict
from uuid import UUID
from fastapi import WebSocket

@dataclass
class LanguageLogicState:
    user_input: Optional[str] = None
    session_state: Optional["SessionState"] = None
    websocket: Optional[WebSocket] = None
    client_id: Optional[UUID] = None
    language_map: Optional[Dict[str, str]] = None
    menu: Optional[str] = None
from sqlalchemy.ext.asyncio import AsyncSession

class LanguageLogic:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def handle_language_selection(
        self,
        user_input: str,
        session_state,
        websocket,
        client_id,
        language_map: dict,
        menu: str,
    ) -> bool:

        lang = language_map.get(user_input.strip())

        if not lang:
            await websocket.send_text(f"❌ Invalid selection.\n{menu}")
            return False

        session_state.language = lang

        await websocket.send_text(
            f"✅ Language set to {lang.upper()}.\nHow can I help you today?"
        )

        await save_session(client_id, session_state.to_dict())
        return True
