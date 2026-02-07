# app/domains/audit/repository.py

from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.audit.models import AuditLog


class AuditRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, log: AuditLog):
        self.db.add(log)
        await self.db.commit()
