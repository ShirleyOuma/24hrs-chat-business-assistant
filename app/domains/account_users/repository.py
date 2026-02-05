import uuid
import traceback
from typing import Optional, List, Tuple

from sqlalchemy import select, update, delete, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.domains.account_users.models import UsersTable
from app.utils.helpers import paginate 
from app.domains.account_users.schemas import UserContext

from app.core.auth.jwt import hash_password

class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------
    # Create
    # -------------------------
    async def create(self, data: UserContext) -> UsersTable:
        try:
            # 1️⃣ Truncate password before hashing
            password_hash = data.password

            # 2️⃣ Create UsersTable instance correctly
            user = UsersTable(
                email=data.email,
                user_name=data.user_name,
                password_hash=password_hash,
                role_id=data.role_id
            )

            self.db.add(user)
            await self.db.commit()
            await self.db.refresh(user)
            return user

        except SQLAlchemyError as e:
            traceback.print_exc()
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Update
    # -------------------------
    async def update(
        self,
        user_id: uuid.UUID,
        data: UserContext,
    ) -> Optional[UsersTable]:
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return None

            # 🔑 update only provided fields
            update_data = data.model_dump(exclude_unset=True)

            for field, value in update_data.items():
                if field == "password":
                    from app.core.auth.jwt import hash_password
                    setattr(user, "password_hash", hash_password(value))
                else:
                    setattr(user, field, value)

            await self.db.commit()
            await self.db.refresh(user)
            return user

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")


    # -------------------------
    # Get by ID
    # -------------------------
    async def get_by_id(self, user_id: uuid.UUID) -> Optional[UsersTable]:
        stmt = select(UsersTable).where(UsersTable.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    # -------------------------
    # Get by email
    # -------------------------
    async def get_by_email(self, email: str) -> Optional[UsersTable]:
        stmt = select(UsersTable).where(UsersTable.email == email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    # -------------------------
    # List (paginated)
    # -------------------------
    async def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[UsersTable], int]:
        return await paginate(
            session=self.db,
            model=UsersTable,
            page=page,
            page_size=page_size,
        )

    # -------------------------
    # Toggle activate user
    # -------------------------  
    async def toggle_active(self, user_id: uuid.UUID) -> UsersTable | None:
        """
        Toggle user's active status.
        """
        try:
            result = await self.db.execute(
                select(UsersTable).where(UsersTable.id == user_id)
            )
            user = result.scalars().first()

            if not user:
                return None

            user.is_active = not user.is_active
            await self.db.commit()
            await self.db.refresh(user)

            return user

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")
    
    
    async def toggle_active_bulk(self, user_ids: List[uuid.UUID]) -> int:
        """
        Toggle is_active for multiple users.
        Returns number of affected rows.
        """
        try:
            stmt = (
                update(UsersTable)
                .where(UsersTable.id.in_(user_ids))
                .values(is_active=~UsersTable.is_active)
            )

            result = await self.db.execute(stmt)
            await self.db.commit()

            return result.rowcount or 0

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Delete
    # -------------------------
    async def delete(self, user_id: uuid.UUID) -> bool:
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return False

            await self.db.delete(user)
            await self.db.commit()
            return True
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    async def delete_bulk(self, user_ids: List[uuid.UUID]) -> int:
        """
        Delete multiple users.
        Returns number of deleted rows.
        """
        try:
            stmt = delete(UsersTable).where(UsersTable.id.in_(user_ids))
            result = await self.db.execute(stmt)
            await self.db.commit()

            return result.rowcount or 0

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Update Password
    # -------------------------
    async def update_password(
                self,
                user_id: uuid.UUID,
                password_hash: str
            ) -> bool:
                try:
                    user = await self.get_by_id(user_id)
                    if not user:
                        # return False
                        raise RuntimeError(f"Database error: {str(e)}")

                    user.password_hash = password_hash
                    await self.db.commit()
                    return True
                except Exception as e:
                    await self.db.rollback()
                    raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Assign Role
    # -------------------------
    async def assign_role(
        self,
        user_id: uuid.UUID,
        role_id: uuid.UUID,
        role_name: str
    ) -> bool:
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return False

            user.role_id = role_id
            user.role = role_name
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Filter Repository
    # -------------------------
    async def get_filtered(
            self,
            page: int,
            page_size: int,
            is_active: Optional[bool] = None,
            role_id: Optional[uuid.UUID] = None,
            email: Optional[str] = None,
        ) -> Tuple[List[UsersTable], int]:

            filters = []

            if is_active is not None:
                filters.append(UsersTable.is_active == is_active)

            if role_id:
                filters.append(UsersTable.role_id == role_id)

            if email:
                filters.append(UsersTable.email.ilike(f"%{email}%"))

            stmt = select(UsersTable)

            if filters:
                stmt = stmt.where(and_(*filters))

            return await paginate(
                session=self.db,
                model=UsersTable,
                page=page,
                page_size=page_size,
            )

