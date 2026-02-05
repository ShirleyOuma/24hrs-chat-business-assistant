import uuid
from typing import Tuple, List, Optional

from sqlalchemy import select 
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from app.domains.account_users.repository import UserRepository
from app.domains.account_users.models import UsersTable
from app.core.auth.jwt import hash_password
from app.domains.account_users.schemas import UserContext
from app.core.auth.jwt import verify_password


class UserService:
    def __init__(self, db):
        self.repo = UserRepository(db)
        self.db = db

    # -------------------------
    # Create user
    # -------------------------
    async def create_user(self, payload: UserContext):
        try:
            user = await self.repo.create(payload)
            return user

        except Exception as e:
            raise RuntimeError(f"Unexpected error while creating user: {str(e)}")

    # -------------------------
    # Get user
    # -------------------------
    async def get_user(self, user_id: uuid.UUID) -> UsersTable:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        return user

    # -------------------------
    # List users (paginated)
    # -------------------------
    async def get_users(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[UsersTable], int]:
        return await self.repo.get_all(page, page_size)

    
    async def get_users_filtered(
        self,
        page: int,
        page_size: int,
        is_active: Optional[bool] = None,
        role_id: Optional[uuid.UUID] = None,
        email: Optional[str] = None,
    ) -> Tuple[List[UsersTable], int]:
        """
        Fetch filtered users with pagination
        """
        try:
            users, total = await self.repo.get_filtered(
                page=page,
                page_size=page_size,
                is_active=is_active,
                role_id=role_id,
                email=email,
            )
            return users, total
        except Exception as e:
            raise RuntimeError(f"Error fetching users: {str(e)}")

    # -------------------------
    # Update user
    # -------------------------
    async def update_user(
        self,
        user_id: uuid.UUID,
        payload: UserContext,
    ) -> UsersTable:
        user = await self.repo.update(user_id, payload)
        if not user:
            raise ValueError("User not found")
        return user

    # -------------------------
    # Toggle activate user
    # ------------------------- 
    async def toggle_user_active(self, user_id: uuid.UUID):
        """
        Enable / disable a user account.
        """
        try:
            user = await self.repo.toggle_active(user_id)

            if not user:
                raise ValueError("User not found")

            return {
                "id": str(user.id),
                "email": user.email,
                "is_active": user.is_active,
            }

        except ValueError:
            raise
        except Exception as e:
            raise RuntimeError(f"Failed to toggle user status: {str(e)}")

    async def toggle_users_active(self, user_ids: List[uuid.UUID]):
        if not user_ids:
            raise ValueError("User IDs list cannot be empty")

        try:
            affected = await self.repo.toggle_active_bulk(user_ids)

            if affected == 0:
                raise ValueError("No users found to update")

            return {
                "affected": affected,
                "action": "toggle_active"
            }

        except ValueError:
            raise
        except Exception as e:
            raise RuntimeError(f"Failed to toggle users: {str(e)}")

    # -------------------------
    # Delete user
    # -------------------------
    async def delete_user(self, user_id: uuid.UUID) -> None:
        deleted = await self.repo.delete(user_id)
        if not deleted:
            raise ValueError("User not found")

    async def delete_users(self, user_ids: List[uuid.UUID]):
        if not user_ids:
            raise ValueError("User IDs list cannot be empty")

        try:
            deleted = await self.repo.delete_bulk(user_ids)

            if deleted == 0:
                raise ValueError("No users found to delete")

            return {
                "deleted": deleted
            }

        except ValueError:
            raise
        except Exception as e:
            raise RuntimeError(f"Failed to delete users: {str(e)}")

    # -------------------------
    # Change Password
    # -------------------------
    async def change_password(self, user_id: str, old_password: str, new_password: str):
        try:
            # 1️⃣ Fetch the user
            user = await self.repo.get_by_id(user_id)
            if not user:
                raise ValueError("User not found")

            # 4️⃣ Hash new password
            password_hash = hash_password(new_password) 

            # 2️⃣ Verify old password
            if not verify_password(old_password, user.password_hash):
                raise ValueError("Old password is incorrect")

            user = await self.repo.update_password(user_id, password_hash)
            return True
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error while changing password: {str(e)}")
        except ValueError as e:
            raise e
        except Exception as e:
            raise RuntimeError(f"Unexpected error while changing password: {str(e)}")

    # -------------------------
    # Validate Password
    # -------------------------
    async def verify_user_password(
                self,
                user_id: uuid.UUID,
                plain_password: str
            ) -> bool:
                user = await self.repo.get_by_id(user_id)
                if not user:
                    return False

                return verify_password(
                    plain_password,
                    user.password_hash
                )
                
    # -------------------------
    # verify_login
    # -------------------------
    async def verify_login(self, email: str, password: str):
        try:
            stmt = select(UsersTable).where(UsersTable.email == email)
            result = await self.db.execute(stmt)
            user = result.scalar_one_or_none()
            if not user or not verify_password(password, user.password_hash):
                raise ValueError("Invalid email or password")
            return user
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error while verifying login: {str(e)}")
        except ValueError as e:
            raise e
        except Exception as e:
            raise RuntimeError(f"Unexpected error while verifying login: {str(e)}")

