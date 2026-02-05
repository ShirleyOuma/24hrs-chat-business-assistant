from app.db.sessions import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sample_data.system import (SYSTEM_PROMPTS, PROMPT_TEMPLATES)

class PromptsData:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.SYSTEM_PROMPTS = SYSTEM_PROMPTS 
        self.PROMPT_TEMPLATES = PROMPT_TEMPLATES
        # self.repo = 

    async def get_system_prompts(self) -> dict:
        return self.SYSTEM_PROMPTS

    async def get_prompt_templates(self):
        return self.PROMPT_TEMPLATES

db=get_db()

promptsData = PromptsData(db=db)

