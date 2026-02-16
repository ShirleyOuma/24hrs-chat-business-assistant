import uuid
from datetime import datetime
from typing import List, Tuple, Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.auth.models import Role, Permission, RefreshToken
from app.utils.helpers import paginate


# -------------------------
# Role Repository
# -------------------------
class RoleRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------
    # Get By Id
    # -------------------------
    async def get_by_id(self, role_id: uuid.UUID) -> Role | None:
        try:
            stmt = select(Role).where(Role.id == role_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Get all
    # -------------------------
    async def get_all(self) -> list[Role]:
        try:
            stmt = select(Role)
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Create
    # -------------------------
    async def create(self, role_data: dict) -> Role:
        try:
            role = Role(**role_data)
            self.db.add(role)
            await self.db.commit()
            await self.db.refresh(role)
            return role
        except IntegrityError as e:
            await self.db.rollback()
            raise ValueError(f"Integrity error: {e.orig}")
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Update
    # -------------------------
    async def update(self, role_id: uuid.UUID, update_data: dict) -> Role | None:
        try:
            stmt = select(Role).where(Role.id == role_id)
            result = await self.db.execute(stmt)
            role = result.unique().scalar_one_or_none()
            if not role:
                return None

            for key, value in update_data.items():
                setattr(role, key, value)

            await self.db.commit()
            await self.db.refresh(role)
            return role
        except IntegrityError as e:
            await self.db.rollback()
            raise ValueError(f"Integrity error: {e.orig}")
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Delete
    # -------------------------
    async def delete(self, role_id: uuid.UUID) -> bool:
        try:
            role = await self.db.get(Role, role_id)
            if not role:
                return False

            await self.db.delete(role)
            await self.db.commit()
            return True

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")
        

    # -------------------------
    # Delete
    # -------------------------
    async def delete_multiple(self, role_ids: List[uuid.UUID]) -> int:
        try:
            stmt = select(Role).where(Role.id.in_(role_ids))
            result = await self.db.execute(stmt)
            roles = result.scalars().all()
            if not roles:
                return 0

            for rl in roles:
                await self.db.delete(rl)

            await self.db.commit()
            return len(permissions)
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Failed to delete Database error: {str(e)}")


    # -------------------------
    # paginated get all
    # -------------------------
    async def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Role], int]:
        return await paginate(
            session=self.db,
            model=Role,
            page=page,
            page_size=page_size,
        )

    # ---------------------
    # LIST PERMISSIONS FOR A ROLE
    # ---------------------
    async def list_permissions(
        self, 
        role_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
    ) -> list[Permission]:
        try:
            res = await paginate(
                session=self.db,
                model=Role,
                filters=[Role.id == role_id],
                page=page,
                page_size=page_size,
            )
            return res
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")


# -------------------------
# Permission Repository
# -------------------------
class PermissionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------
    # Get by ID
    # -------------------------
    async def get_by_id(self, permission_id: uuid.UUID) -> Permission | None:
        try:
            stmt = select(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # ---------------------
    # GET ALL ROLES
    # ---------------------
    async def get_all(self, page: Optional[int] = 1, page_size: Optional[int] = 20,) -> list[Role]:
        try:
            res = await paginate(
                session=self.db,
                model=Role,
                page=page,
                page_size=page_size,
            )
            
            return res

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Get all permissions
    # -------------------------
    async def get_all(self) -> list[Permission]:
        try:
            
            return await paginate(
                session=self.db,
                model=Permission,
                page=page,
                page_size=page_size,
            )
            
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Create new permission
    # -------------------------
    async def create(self, data: dict) -> Permission:
        try:
            permission = Permission(**data)
            self.db.add(permission)
            await self.db.commit()
            await self.db.refresh(permission)
            return permission
        except IntegrityError as e:
            await self.db.rollback()
            raise ValueError(f"Integrity error: {e.orig}")
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Update existing permission
    # -------------------------
    async def update(self, permission_id: uuid.UUID, update_data: dict) -> Permission | None:
        try:
            stmt = select(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)
            permission = result.unique().scalar_one_or_none()  # ⚡ use unique()

            if not permission:
                return None
            # Check for duplicates
            # for key, value in update_data.items():
            #     setattr(permission, key, value)

            await self.db.commit()
            await self.db.refresh(permission)
            return permission

        except IntegrityError as e:
            await self.db.rollback()
            raise ValueError(f"Integrity error: {e.orig}")
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Delete a single permission
    # -------------------------
    async def delete(self, permission_id: uuid.UUID) -> bool:
        try:
            # Use a "plain" select without loading relationships
            stmt = select(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)
            permission = result.unique().scalar_one_or_none()

            if not permission:
                return False

            await self.db.delete(permission)
            await self.db.commit()
            return True

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Delete multiple permissions
    # -------------------------
    async def delete_multiple(self, permission_ids: List[uuid.UUID]) -> int:
        """
        Deletes multiple permissions in a single transaction.
        Returns the number of permissions deleted.
        """
        try:
            stmt = select(Permission).where(Permission.id.in_(permission_ids))
            result = await self.db.execute(stmt)
            permissions = result.scalars().all()
            if not permissions:
                return 0

            for permission in permissions:
                await self.db.delete(permission)

            await self.db.commit()
            return len(permissions)
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # paginated get all
    # -------------------------
    async def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Permission], int]:
        return await paginate(
            session=self.db,
            model=Permission,
            page=page,
            page_size=page_size,
        )


# -------------------------
# Role Permission Repository
# -------------------------
class RolePermissionRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_role(self, role_id: uuid.UUID) -> Role | None:
        result = await self.db.execute(
            select(Role).where(Role.id == role_id)
        )
        return result.unique().scalar_one_or_none()

    async def get_permissions(self, permission_ids: list[uuid.UUID]) -> list[Permission]:
        result = await self.db.execute(
            select(Permission).where(Permission.id.in_(permission_ids))
        )
        return result.scalars().all()

    

    async def assign_permissions(
        self,
        role_id: uuid.UUID,
        permission_ids: List[uuid.UUID],
        replace: bool = True,
    ) -> Role:
        """
        Assign permissions to role.
        If replace=True → overwrite existing permissions
        """
        try:
            result = await self.db.execute(
                select(Role).where(Role.id == role_id)
            )
            role = result.unique().scalar_one_or_none()

            if not role:
                raise ValueError("Role not found")

            result = await self.db.execute(
                select(Permission).where(Permission.id.in_(permission_ids))
            )
            permissions = result.unique().scalars().all()

            if not permissions:
                raise ValueError("No valid permissions found")

            if replace:
                role.permissions = permissions
            else:
                for perm in permissions:
                    if perm not in role.permissions:
                        role.permissions.append(perm)

            await self.db.commit()
            await self.db.refresh(role)
            return role

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    async def clear_permissions(self, role_id: uuid.UUID) -> Role:
        try:
            role = await self.get_role(role_id)
            if not role:
                raise ValueError("Role not found")

            role.permissions.clear()  # 🔥 deletes from role_permissions table
            await self.db.commit()
            await self.db.refresh(role)
            return role

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

            
# -------------------------
# RefreshToken Repository
# -------------------------

class RefreshTokenRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------
    # Create a new token
    # -------------------------
    async def create(self, user_id: uuid.UUID, token_hash: str, expires_at: datetime) -> RefreshToken:
        try:
            token = RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
            self.db.add(token)
            await self.db.commit()
            await self.db.refresh(token)
            return token
        except IntegrityError as e:
            await self.db.rollback()
            raise ValueError(f"Integrity error: {e.orig}")
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Revoke a single token
    # -------------------------
    async def revoke(self, token_id: uuid.UUID) -> bool:
        try:
            stmt = select(RefreshToken).where(RefreshToken.id == token_id)
            result = await self.db.execute(stmt)
            token = result.scalar_one_or_none()
            if not token:
                return False

            token.revoked = True
            await self.db.commit()
            return True
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Revoke multiple tokens
    # -------------------------
    async def revoke_multiple(self, token_ids: List[uuid.UUID]) -> int:
        try:
            stmt = select(RefreshToken).where(RefreshToken.id.in_(token_ids))
            result = await self.db.execute(stmt)
            tokens = result.scalars().all()
            if not tokens:
                return 0

            for token in tokens:
                token.revoked = True

            await self.db.commit()
            return len(tokens)
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Delete a single token
    # -------------------------
    async def delete(self, token_id: uuid.UUID) -> bool:
        try:
            stmt = select(RefreshToken).where(RefreshToken.id == token_id)
            result = await self.db.execute(stmt)
            token = result.scalar_one_or_none()
            if not token:
                return False

            await self.db.delete(token)
            await self.db.commit()
            return True
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Delete multiple tokens
    # -------------------------
    async def delete_multiple(self, token_ids: List[uuid.UUID]) -> int:
        """
        Deletes multiple tokens in a single transaction.
        Returns the number of tokens deleted.
        """
        try:
            stmt = select(RefreshToken).where(RefreshToken.id.in_(token_ids))
            result = await self.db.execute(stmt)
            tokens = result.scalars().all()
            if not tokens:
                return 0

            for token in tokens:
                await self.db.delete(token)

            await self.db.commit()
            return len(tokens)
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # Get all active tokens for a user
    # -------------------------
    async def get_active_tokens(self, user_id: uuid.UUID) -> list[RefreshToken]:
        try:
            stmt = select(RefreshToken).where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked == False,
                RefreshToken.expires_at > datetime.utcnow()
            )
            result = await self.db.execute(stmt)
            return result.scalars().all()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")

    # -------------------------
    # paginated get all
    # -------------------------
    async def get_all(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[RefreshToken], int]:
        return await paginate(
            session=self.db,
            model=RefreshToken,
            page=page,
            page_size=page_size,
        )

    async def get_by_hash(self, token_hash: str):
        stmt = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked == False,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def rotate(self, token: RefreshToken, new_hash: str, expires_at: datetime):
        token.revoked = True

        new_token = RefreshToken(
            user_id=token.user_id,
            token_hash=new_hash,
            expires_at=expires_at,
        )

        self.db.add(new_token)
        await self.db.commit()
        await self.db.refresh(new_token)
        return new_token