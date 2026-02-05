

from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

class AnalyticsManager:
    def __init__(
        self, 
        db: Optional[AsyncSession], 
        # analytics = AnalyticsManager
        ):
        self.db = db
        # self.analytics = analytics