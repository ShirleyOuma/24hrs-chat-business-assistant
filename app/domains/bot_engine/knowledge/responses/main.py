from app.db.sessions import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sample_data.system import (SYSTEM_PROMPTS, PROMPT_TEMPLATES, AI_DOMAIN_RESPONSES)

class BotResponseData:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.AI_DOMAIN_RESPONSES = AI_DOMAIN_RESPONSES 
        # self.repo = 

    async def get_domain_response(self):
        return self.AI_DOMAIN_RESPONSES



def get_domain_response(self):
    return self.AI_DOMAIN_RESPONSES