from datetime import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import update, delete
from app.domains.accounts.models import Accounts


class AccountsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------
    # Create
    # -------------------------
    async def create(self, account_data: dict) -> Accounts:
        try:
            account = Accounts(**account_data)
            # 1️⃣ Check if account exists (by unique field)
            stmt = select(Accounts).where(
                Accounts.email == account_data["email"]
            )
            result = await self.db.execute(stmt)
            account = result.scalar_one_or_none()

            if account:
                raise ValueError(f"Error: account already exists")

            self.db.add(account)
            await self.db.commit()
            await self.db.refresh(account)
            return account
        except IntegrityError as e:
            await self.db.rollback()
            raise ValueError(f"Integrity error: {str(e.orig)}")
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Read
    # -------------------------
    async def get_by_id(self, account_id) -> Optional[Accounts]:
        try:
            result = await self.db.execute(select(Accounts).where(Accounts.id == account_id))
            return result.scalars().first()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    async def get_all(
        self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None
    ) -> List[Accounts]:
        try:
            query = select(Accounts)
            if is_active is not None:
                query = query.where(Accounts.is_active == is_active)
            result = await self.db.execute(query.offset(skip).limit(limit))
            return result.scalars().all()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Update
    # -------------------------
    async def update(self, account_id, update_data: dict):
        stmt = select(Accounts).where(Accounts.id == account_id)
        result = await self.db.execute(stmt)
        account = result.scalar_one_or_none()

        if not account:
            return None

        for key, value in update_data.items():
            setattr(account, key, value)

        account.updated_at = datetime.utcnow()

        await self.db.commit()
        await self.db.refresh(account)

        return account

    # -------------------------
    # Delete
    # -------------------------
    async def delete(self, account_id) -> bool:
        try:
            stmt = delete(Accounts).where(Accounts.id == account_id)
            result = await self.db.execute(stmt)
            await self.db.commit()
            return result.rowcount > 0
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")
