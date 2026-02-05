from typing import Optional, List, Dict
from pydantic import BaseModel, EmailStr, ValidationError, constr

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.domains.accounts.repository import AccountsRepository
from app.domains.accounts.models import Accounts


# Pydantic schemas for validation
class AccountCreateSchema(BaseModel):
    email: EmailStr
    website: constr(min_length=1)
    phone_no: constr(min_length=5)
    company_name: constr(min_length=1)
    business_type: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    account_metadata: Optional[Dict] = None
    is_active: Optional[bool] = True

class AccountUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    phone_no: Optional[str] = None
    company_name: Optional[str] = None
    business_type: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    account_metadata: Optional[Dict] = None
    is_active: Optional[bool] = None

    model_config = {
        "extra": "forbid"  # 👈 prevents unknown fields
    }

class AccountsService:
    def __init__(self, db: AsyncSession):
        self.repo = AccountsRepository(db)
        self.db = db

    # -------------------------
    # Create Account
    # -------------------------
    async def create_account(self, payload: dict) -> Accounts:
        try:
            validated_data = AccountCreateSchema(**payload)
            account = await self.repo.create(validated_data.dict())
            return account
        except ValidationError as e:
            # Catch pydantic validation errors
            raise ValueError(f"Validation error: {e.errors()}")
        except Exception as e:
            # Catch all other exceptions
            raise RuntimeError(f"Failed to create account: {str(e)}")

    # -------------------------
    # Get Account by ID
    # -------------------------
    async def get_account(self, account_id) -> Optional[Accounts]:
        try:
            stmt = select(Accounts).where(Accounts.id == account_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Get All Accounts
    # -------------------------
    async def get_accounts(
        self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None
    ) -> List[Accounts]:
        try:
            accounts = await self.repo.get_all(skip=skip, limit=limit, is_active=is_active)
            return accounts
        except Exception as e:
            raise RuntimeError(f"Failed to fetch accounts: {str(e)}")

    # -------------------------
    # Update Account
    # -------------------------
    async def update_account(self, account_id, payload: dict) -> Accounts:
        try:
            validated_data = AccountUpdateSchema(**payload)

            update_data = validated_data.model_dump(exclude_unset=True)

            if not update_data:
                raise ValueError("No fields provided for update")
    
            account = await self.repo.update(account_id, update_data)

            if not account:
                raise ValueError("Account not found")

            return account

        except ValidationError as e:
            raise ValueError(e.errors())

        except Exception as e:
            raise RuntimeError(f"Failed to update account: {str(e)}")

    # -------------------------
    # Delete Account
    # -------------------------
    async def delete_account(self, account_id) -> bool:
        try:
            deleted = await self.repo.delete(account_id)
            if not deleted:
                raise ValueError("Account not found or already deleted")
            return deleted
        except Exception as e:
            raise RuntimeError(f"Failed to delete account: {str(e)}")
