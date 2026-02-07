import jwt

from typing import List, Literal
from sqlalchemy.orm import Session as DBSession
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import Depends, HTTPException, Request, HTTPException
from fastapi.security import OAuth2PasswordBearer
from fastapi.templating import Jinja2Templates

from app.core.auth.jwt import decode_token
from app.domains.sessions.models import Session
from app.domains.sessions.schemas import SessionContext
from app.domains.auth.services import AuthService
from app.db.sessions import get_db
from app.domains.account_users.repository import UserRepository

templates = Jinja2Templates(directory="templates")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# ------------------------------------------
# get_current_user
# Authenticate + load session + user
# ------------------------------------------
async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
    auth_header_token: str = Depends(oauth2_scheme),
):
    try:
        
        if not auth_header_token:
            raise HTTPException(status_code=401, detail="Authorization header missing")

        # Remove "Bearer " prefix if present
        token = auth_header_token.split(" ")[-1]

        payload = decode_token(token=token, expected_type="access")

        sid = payload.get("sid")
        user_id = payload.get("sub")

        if not sid or not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")

        session = await db.get(Session, sid)
        if not session or not session.is_active:
            raise HTTPException(status_code=401, detail="Session expired")

        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)

        if not user or not user.is_active:
            raise HTTPException(status_code=403, detail="User inactive")

        # 🔥 Attach context
        request.state.user = {
            "id": user.id,
            "role": user.role,
            "permissions": payload.get("permissions", {}),
            "sid": sid,
        }

        return request.state.user

    except Exception as e:
        raise e

# ------------------------------------------
# get_current_session
# Session-only context (optional)
# ------------------------------------------
async def get_current_session(
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SessionContext:
    session = await db.get(Session, user["sid"])

    return SessionContext(
        session_id=session.id,
        user_id=session.user_id,
        device_id=session.device_id,
        ip_address=session.ip_address,
        user_agent=session.user_agent,
        started_at=session.created_at,
    )

# ------------------------------------------
# get_current_session
# Session-only context (optional)
# ------------------------------------------
async def get_current_session(
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SessionContext:

    get_session = user["Session"]
    
    session = await db.get(Session, get_session["sid"])

    return SessionContext(
        session_id=session.id,
        user_id=session.user_id,
        device_id=session.device_id,
        ip_address=session.ip_address,
        user_agent=session.user_agent,
        started_at=session.created_at,
    )


# ------------------------------------------
# get_current_user_from_cookie
# Cookie-based auth (optional)
# ------------------------------------------
async def get_current_user_from_cookie(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401)

    payload = decode_token(token)
    request.state.user = payload
    return payload

# ------------------------------------------
# require_permission
# Cookie-based auth (optional)
# ------------------------------------------
def require_permission(permission: str):
    async def dependency(
        request: Request,
        user=Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ):
        permissions = user.get("permissions", {})
        granted = bool(permissions.get(permission))

        # ---- AUDIT LOG (ALLOW + DENY) ----
        # try:
        #     audit_service = AuditService(AuditRepository(db))
        #     await audit_service.log(
        #         action="PERMISSION_CHECK",
        #         user_id=user.get("id"),
        #         session_id=user.get("sid"),
        #         required_permission=permission,
        #         permission_granted=granted,
        #         path=request.url.path,
        #         method=request.method,
        #         metadata={
        #             "role": user.get("role"),
        #         },
        #     )
        # except Exception:
        #     # Audit must never block auth
        #     pass

        if not granted:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to perform this action.",
            )

        return user

    return dependency


# ------------------------------------------
# require_roles
# Require Use Specific Roles (RBAC)
# ------------------------------------------
def require_roles(
    roles: List[str],
    mode: Literal["ANY", "ALL"] = "ANY",  # ANY = OR, ALL = AND
):
    async def dependency(
        request: Request,
        user=Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ):
        user_role = user.get("role")

        if not user_role:
            raise HTTPException(status_code=401, detail="User role missing")

        if mode == "ANY":
            granted = user_role in roles
        else:  # ALL (rare but supported)
            granted = all(r == user_role for r in roles)

        # ---- AUDIT LOG ----
        try:
            audit_service = AuditService(AuditRepository(db))
            await audit_service.log(
                action="ROLE_CHECK",
                user_id=user.get("id"),
                session_id=user.get("sid"),
                required_roles=roles,
                mode=mode,
                granted=granted,
                path=request.url.path,
                method=request.method,
            )
        except Exception:
            pass  # logging must not break auth

        if not granted:
            raise HTTPException(
                status_code=403,
                detail="You do not have the required role to access this resource.",
            )

        return user

    return dependency


# ------------------------------------------
# get_current_user_from_cookie
# Cookie-based auth (optional)
# ------------------------------------------
async def get_current_user_from_cookie(request: Request, db: AsyncSession = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = decode_token(token= token, expected_type="access")  # verify token, expiration, etc.
        user_id = payload["sub"]
        auth_service = AuthService(db)
        user = await auth_service.repo_user.get_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(status_code=403, detail="User inactive or not found")
        return user
    except Exception as e:
        raise e
