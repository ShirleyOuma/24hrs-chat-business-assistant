

from app.db.sessions import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sample_data.language import (LANG_MAP, GREETING_LANG_MAP)
from app.db.sessions import get_db

class LanguageData:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.LANG_MAP = LANG_MAP 
        self.GREETING_LANG_MAP = GREETING_LANG_MAP
        # self.repo = 

    async def get_language_map(self):
        return self.LANG_MAP

    async def get_Greeting_language_map(self):
        return self.GREETING_LANG_MAP

    async def get_Greeting_language_map(self):
        return ["paul", "mike", "peter", "Ian"]


db=get_db()

languageData = LanguageData(db=db)
