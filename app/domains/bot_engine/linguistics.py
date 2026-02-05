from uuid import UUID
from dataclasses import dataclass
from typing import Optional, Dict
from fastapi import WebSocket
from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.analytics.services import AnalyticsManager

@dataclass
class LanguageLogicState:
    user_input: Optional[str] = None
    session_state: Optional["SessionState"] = None
    websocket: Optional[WebSocket] = None
    client_id: Optional[UUID] = None
    language_map: Optional[Dict[str, str]] = None
    menu: Optional[str] = None

class LanguageLogic:
    def __init__(
        self, 
        db: AsyncSession, 
        analytics = AnalyticsManager
        ):
        self.db = db
        self.analytics = analytics

    async def detect_language(
        self,
        user_input: str,
        session_state,
        websocket,
        client_id
    ) -> str:

        language = "en"
        
        return language
