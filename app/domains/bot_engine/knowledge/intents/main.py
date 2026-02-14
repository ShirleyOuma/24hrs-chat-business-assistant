from app.db.sessions import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sample_data.intents import INTENTS, INTENT_SLOTS
from app.db.sessions import get_db
from typing import Optional, List, Dict

class IntentsData:
    """
    Intent provider.
    Today: static Python list
    Tomorrow: DB-backed
    """
    def __init__(self, db: Optional[AsyncSession]):
        self.db = db
        # self.repo = 

    async def get_intents_async(self) -> List[Dict]:
        """
        Return intents as JSON-serializable list
        """
        # Todo 🔹  Later:
        # return await self.repo._get_from_db()
        return INTENTS

    async def get_slots_async(self) -> List[Dict]:
        # Todo 🔹  Later:
        # return await self.repo._get_from_db()
        return INTENT_SLOTS

def get_intents() -> List[Dict]:
    """
    Return intents as JSON-serializable list
    """
    # Todo 🔹  Later:
    # return await self.repo._get_from_db()

    return INTENTS


def get_slots() -> List[Dict]:
    # Todo 🔹  Later:
    # return await self.repo._get_from_db()
    return INTENT_SLOTS