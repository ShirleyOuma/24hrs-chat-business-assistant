import traceback

from uuid import UUID
from typing import List
from datetime import datetime, timedelta
from pydantic import BaseModel, EmailStr, ValidationError, constr

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Request, Response, HTTPException
from fastapi.responses import RedirectResponse

from app.core.exception_handlers.main import handle_Service_exception
from app.core.auth.jwt import verify_password, hash_refresh_token, generate_refresh_token

from app.domains.sessions.services import SessionService
from app.domains.account_users.repository import UserRepository
from app.domains.auth.models import Role, Permission, RefreshToken
from app.domains.auth.repository import RoleRepository, RolePermissionRepository, PermissionRepository, RefreshTokenRepository
from app.domains.auth.schemas import LoginResponse, UserResponse, SessionResponse, TokenResponse
from app.domains.utils.services import ServiceResponse

from app.core.settings import settings as app_settings

class RoleService:
    def __init__(self, db: AsyncSession):
        self.repo = RoleRepository(db)
        self.db = db

    async def get_role(self, role_id: UUID):
        try:
            
            role = await self.repo.get_by_id(role_id)

            return ServiceResponse(
                data = role,
                message="rle retrieved successfully",
                status_code=201
                )

        except Exception as e:
            raise RuntimeError(f"Failed to fetch role: {str(e)}")

    async def get_roles(
        self, page: int = 1, page_size: int = 20
    ) -> dict:
        items, page, total, page_size = await self.repo.get_all(page, page_size)
        return ServiceResponse(
                data = items,
                message="ticket Updated successfully",
                page=page,
                page_size=page_size,
                total=total,
                status_code= 200,
            ) 

    async def create_role(self, data: dict):
        try:
            role = await self.repo.create(data)
    
            return ServiceResponse(
                data = role,
                message="Role Created Successfully"
                )

        except ValidationError as e:
            raise ValueError(f"Validation error: {e.errors()}")
        except Exception as e:
            raise RuntimeError(f"Failed to create role: {str(e)}")


    async def update_role(self, role_id: UUID, data: dict):
        try:
            role = await self.repo.update(role_id, data)
            if not role:
                raise ValueError("Role not found")
    
            return ServiceResponse(
                data = role,
                message="Role Updated Successfully"
                )

        except ValidationError as e:
            raise ValueError(f"Validation error: {e.errors()}")
        except Exception as e:
            raise RuntimeError(f"Failed to update role: {str(e)}")


    async def delete_role(self, role_id: UUID):
        try:
            deleted = await self.repo.delete(role_id)
    
            return ServiceResponse(
                data = role,
                message=f"Role {role_id} Deleted Successfully"
                )

            if not deleted:
                raise ValueError("Role not found")
            return deleted
        except Exception as e:
            raise RuntimeError(f"Failed to delete role: {str(e)}")


    async def list_permissions(self, role_id: UUID):
        try:
            return await self.repo.list_permissions(role_id)
    
            return ServiceResponse(
                    data = role,
                    message="rle retrieved successfully",
                    page = page,
                    page_size = page_size,
                    total = total,
                    status_code=201
                )

        except Exception as e:
            raise RuntimeError(f"Failed to list permissions: {str(e)}")



    async def list_roles_by_permission(self, permission_id: UUID) -> list[Role]:
        try:
            stmt = select(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)
            permission = result.scalar_one_or_none()
            if not permission:
                return []

            return permission.roles  # SQLAlchemy relationship returns list
        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error: {str(e)}")


class RolePermissionService:
    def __init__(self, db: AsyncSession):
        self.repo = RolePermissionRepository(db)

    async def replace_permissions(
        self, role_id: UUID, permission_ids: list[UUID]
    ) -> Role:
        return await self.repo.assign_permissions(
            role_id=role_id,
            permission_ids=permission_ids,
            replace=True,
        )

    async def assign_permissions_to_role(
        self, role_id: UUID, permission_ids: list[UUID]
    ) -> Role:
        return await self.repo.assign_permissions(
            role_id=role_id,
            permission_ids=permission_ids,
            replace=False,
        )

    async def clear_permissions(self, role_id: UUID) -> Role:
        return await self.repo.clear_permissions(role_id)


class PermissionService:
    def __init__(self, db: AsyncSession):
        self.repo = PermissionRepository(db)
        self.db = db

    async def get_permission(self, permission_id: UUID):
        try:
            
            stmt = select(Permission).where(Permission.id == permission_id)
            result = await self.db.execute(stmt)

            if not result:
                raise ValueError("Permission not found")
            return result.unique().scalar_one_or_none()
        except Exception as e:
            raise RuntimeError(f"Failed to fetch permission: {str(e)}")
    

    # ✅ Paginated get all
    async def get_permissions(
        self, page: int = 1, page_size: int = 20
    ) -> dict:
        try:

            items, page, total, page_size  = await self.repo.get_all(page, page_size)
            
            return ServiceResponse(
                    data = items,
                    message="Permissions Retrieved Successfully",
                    page=page,
                    page_size=page_size,
                    total=total,
                    status_code= 200,
                ) 

        except Exception as e:
            raise RuntimeError(f"Failed to fetch permission: {str(e)}")

    async def create_permission(self, data: dict):
        try:
            return await self.repo.create(data)
        except ValidationError as e:
            raise ValueError(f"Validation error: {e.errors()}")
        except Exception as e:
            raise RuntimeError(f"Failed to create permission: {str(e)}")

    async def update_permission(self, permission_id: UUID, data: dict):
        try:
            permission = await self.repo.update(permission_id, data)
            if not permission:
                raise ValueError("Permission not found")
            return permission
        except ValidationError as e:
            raise ValueError(f"Validation error: {e.errors()}")
        except Exception as e:
            raise RuntimeError(f"Failed to update permission: {str(e)}")

    async def delete_permission(self, permission_id: UUID):
        try:
            deleted = await self.repo.delete(permission_id)
            return deleted
        except Exception as e:
            raise RuntimeError(f"Failed to delete permission: {str(e)}")

    async def delete_multiple_permissions(self, permission_ids: list[UUID]):
        try:
            return await self.repo.delete_multiple(permission_ids)
        except Exception as e:
            raise RuntimeError(f"Failed to delete multiple permissions: {str(e)}")


class RefreshTokenService:
    def __init__(self, db: AsyncSession):
        self.repo = RefreshTokenRepository(db)

    async def create_token(self, user_id: UUID, token_hash: str, ttl_minutes: int = 60):
        try:
            expires_at = datetime.utcnow() + timedelta(minutes=ttl_minutes)
            return await self.repo.create(user_id, token_hash, expires_at)
        except Exception as e:
            raise RuntimeError(f"Failed to create token: {str(e)}")

    async def revoke_token(self, token_id: UUID):
        try:
            revoked = await self.repo.revoke(token_id)
            if not revoked:
                raise ValueError("Token not found")
            return revoked
        except Exception as e:
            raise RuntimeError(f"Failed to revoke token: {str(e)}")

    async def revoke_multiple_tokens(self, token_ids: list[UUID]):
        try:
            return await self.repo.revoke_multiple(token_ids)
        except Exception as e:
            handle_Service_exception(e, "REVOKE TOKENS")

    async def delete_token(self, token_id: UUID):
        try:
            deleted = await self.repo.delete(token_id)
            if not deleted:
                raise ValueError("Token not found")
            return deleted
        except Exception as e:
            handle_Service_exception(e, "DELETE TOKENS")

    async def delete_multiple_tokens(self, token_ids: list[UUID]):
        try:
            return await self.repo.delete_multiple(token_ids)
        except Exception as e:
            handle_Service_exception(e, "DELETE TOKENS")

    async def list_active_tokens(self, user_id: UUID):
        try:
            return await self.repo.get_active_tokens(user_id)
        except Exception as e:
            handle_Service_exception(e, "LIST TOKENS")

    async def list_tokens(self, page: int = 1, page_size: int = 20):
        try:

            items, page, total, page_size  =  await self.repo.get_all(page, page_size)
            return ServiceResponse(
                    data = items,
                    message="Permissions Retrieved Successfully",
                    page=page,
                    page_size=page_size,
                    total=total,
                    status_code= 200,
                )        

        except Exception as e: 
            handle_Service_exception(e, "LOGIN")


class AuthService:
    def __init__(self, db: AsyncSession):
        self.repo = RefreshTokenRepository(db)
        self.repo_user = UserRepository(db)
        self.session = SessionService(db)
        self.tk_services = RefreshTokenService(db)
        self.db = db

    # -------------------------------
    # Login method
    # -------------------------------
    async def login(self, email: str, password: str, req: Request, res: Response) -> ServiceResponse:
        try:
    
            # 1️⃣ Fetch user by email
            user = await self.repo_user.get_by_email(email=email)

            if not user:
                raise HTTPException(status_code=401, detail="Invalid credentials")

            # 2️⃣ Verify password
            if not verify_password(password, user.password_hash):
                raise HTTPException(status_code=401, detail="Invalid credentials")


            # 4️⃣ Create session row
            session = await self.session.create_session(
                user=user,
                req=req
            )

            # 4️⃣ Save Token to Db
            if(session["access_token"]):
                await self.tk_services.create_token(
                    user_id=user.id,
                    token_hash=session["access_token"],
                )

            response = RedirectResponse(url="/dashboard/chat")  # redirect to protected page

            # Create session & token
            session_data = session
            # session_data.access_token = session["access_token"]
            # session_data.refresh_token = session["refresh_token"]

            # -----------------------------
            # Cookie handling
            # -----------------------------
            # Check for existing cookie for this user
            existing_cookie = req.cookies.get("access_token")
            if existing_cookie:
                # Optionally revoke previous token
                await self.tk_services.revoke_token(existing_cookie)

            # Set new cookie
            res.set_cookie(
                key="access_token",
                value=session["access_token"],
                httponly=True,
                max_age=app_settings.ACCESS_TOKEN_TTL * 60,
                secure=False,  # True in production with HTTPS
                samesite="lax",
            )

            # TODO: CREATE LOGS
            tks = existing_cookie = req.cookies.get("access_token")

            # 6️⃣ Return standardized response
            res = LoginResponse(
                user=UserResponse.model_validate(user),
                session=SessionResponse.model_validate(session["data"]),
                tokens=TokenResponse(
                    access_token=session["access_token"],
                    refresh_token=session["refresh_token"],
                    expires_in=app_settings.ACCESS_TOKEN_TTL * 60,
                ),
            )

            return ServiceResponse(
                    data = res,
                    message="Login Success",
                    status_code= 200,
                ) 

        except Exception as e: 
            handle_Service_exception(e, "LOGIN")

    
    async def refresh(
        self,
        user:str,
        refresh_token_raw: str,
        req:Request
    ):
        try:
    
            token_hash = hash_refresh_token(refresh_token_raw)

            token = await self.repo.get_by_hash(token_hash)

            if not token:
                raise HTTPException(status_code=401, detail="Invalid refresh token")

            if token.expires_at < datetime.utcnow():
                raise HTTPException(status_code=401, detail="Refresh token expired")

            # 🔄 Rotate refresh token
            new_refresh_raw = generate_refresh_token()
            new_refresh_hash = hash_refresh_token(new_refresh_raw)

            new_token = await self.repo.rotate(
                token,
                new_refresh_hash,
                datetime.utcnow() + timedelta(days=30),
            )

            # 4️⃣ Create session row
            session = await self.session.create_session(
                user=user,
                req=req
            )

            # 4️⃣ 🔐 New access token
            if(session["access_token"]):
                await self.tk_services.create_token(
                    user_id=user.id,
                    token_hash=session["access_token"],
                )

            # 6️⃣ Return standardized response
            res = LoginResponse(
                user=UserResponse.model_validate(user),
                session=SessionResponse.model_validate(session["data"]),
                tokens=TokenResponse(
                    access_token=access_token,
                    refresh_token=new_refresh_raw,
                    expires_in=ACCESS_TOKEN_TTL * 60,
                ),
            )
            
            return ServiceResponse(
                    data = res,
                    message="Login Success",
                    status_code= 200,
                )

        except Exception as e: 
            handle_Service_exception(e, "UPDATE TICKET")


    async def logout(
                self,
                db: AsyncSession,
                refresh_token_raw: str,
        ):
            token_hash = hash_refresh_token(refresh_token_raw)

            token = await self.repo.get_by_hash(refresh_token_raw)
            if not token:
                return True  # already logged out

            token.revoked = True

            # Optional: invalidate session
            stmt = select(Session).where(Session.refresh_token == token_hash)
            result = await db.execute(stmt)
            session = result.scalar_one_or_none()

            if session:
                session.is_active = False

            await db.commit()

            return ServiceResponse(
                    data = res,
                    message="Log Out Success",
                    status_code= 200,
                )

    async def logout(
        self,
        refresh_token_raw: str,
    ):
        token_hash = hash_refresh_token(refresh_token_raw)

        token = await self.refresh_repo.get_by_hash(token_hash)
        if not token:
            return True  # already logged out

        token.revoked = True

        # Optional: invalidate session
        stmt = select(Session).where(Session.refresh_token == token_hash)
        result = await db.execute(stmt)
        session = result.scalar_one_or_none()

        if session:
            session.is_active = False

        await db.commit()

        # Revoke token
        await self.logout(refresh_token_raw)
        
        # TODO: CREATE LOGS

        return ServiceResponse(
                data = res,
                message="Log Out Success",
                status_code= 200,
            )



    # -----------------------------
    # Login with cookie
    # -----------------------------
    async def login_with_cookie(self, email: str, password: str, request: Request, response: Response):
        # Normal login flow
        user = await self.repo_user.get_by_email(email)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        # Create session & token
        session_data = await self.session.create_session(user=user, req=request)
        access_token = session_data.get("access_token")
        refresh_token = session_data.get("refresh_token")

        # -----------------------------
        # Cookie handling
        # -----------------------------
        # Check for existing cookie for this user
        existing_cookie = request.cookies.get("access_token")
        if existing_cookie:
            # Optionally revoke previous token
            await self.tk_services.revoke_token(existing_cookie)

        # Set new cookie
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            max_age=app_settings.ACCESS_TOKEN_TTL * 60,
            secure=False,  # True in production with HTTPS
            samesite="lax",
        )

        # Return the payload
        res = {
            "user": UserResponse.model_validate(user),
            "session": SessionResponse.model_validate(session_data["data"]),
            "tokens": TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_in=app_settings.ACCESS_TOKEN_TTL * 60,
            ),
        }

        return ServiceResponse(
                data = res,
                message="Log Out Success",
                status_code= 200,
            )
