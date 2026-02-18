from uuid import UUID
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
    Body,
    Request,
    Response
)
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session as DBSession

from app.db.sessions import get_db
from app.utils.helpers import api_response,ApiResponse

from app.domains.account_users.schemas import UserContext
from app.domains.account_users.schemas import BulkUserIds
from app.domains.account_users.service import UserService
from app.domains.auth.services import AuthService
from app.domains.sessions.schemas import SessionContext
from app.domains.auth.schemas import LoginResponse, LoginPayload
from app.domains.utils.services import ServiceResponse

from app.core.auth.jwt import verify_password
from app.core.exception_handlers.main import handle_api_exception
from app.core.auth.dependencies import require_roles, get_current_session, get_current_user, get_current_user_from_cookie, oauth2_scheme

router = APIRouter(prefix="/auth", tags=["admin, login, logout"])

# ================================================================
# AUTHENTICATION ENDPOINTS
# ================================================================
# ----------------------------------------------------------------
# AUT: LOGOUT
# URL : "/auth/login"
# Desc: "log in user"
# ----------------------------------------------------------------
@router.post("/login", response_model=ApiResponse)
async def login(
    payload: LoginPayload,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):

    try:

        auth = AuthService(db)

        res = await auth.login(
            email=payload.email,
            password=payload.password,
            req=request,
            res=response
        )

        return api_response(res)

    except Exception as e:
        # return handle_api_exception(e, endpoint="/auth/login")
        raise e
        # ----------------------------------------------------------------
# AUT: REFRESH TOKEN
# URL : "/auth/refresh"
# Desc: "refresh refresh token"
# -------------------------------------------------------s---------
@router.post("/refresh")
async def refresh_token(
    refresh_token: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
):
    try:

        token = req.headers.get("Authorization")

        auth = AuthService(db)

        return await auth.refresh(refresh_token)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        return handle_api_exception(e, endpoint="/auth/refresh")
# ----------------------------------------------------------------
# AUT: LOGOUT
# URL : "/auth/logout"
# Desc: "log out user/ revoke session"
# ----------------------------------------------------------------
@router.post("/logout")
async def refresh_token(
    req: Request,
    refresh_token: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
):
    try:

        token = req.headers.get("Authorization")
        auth = AuthService(db)

        return await auth.logout(refresh_token)

    except Exception as e:
        return handle_api_exception(e, endpoint="/logout")


# ================================================================
# AUTH DEPENDENCIES ENDPOINTS
# ================================================================
# ----------------------------------------------------------------
# AUT DEPENDENCY: Test Get DB
# URL : "/auth/db/test"
# Desc: "test Db Connections"
# ----------------------------------------------------------------
@router.get("/db/test")
def test_db(db: DBSession = Depends(get_db)):

    try:

        return {
            "status": "ok",
            "db_connected": True,
            "db_type": str(type(db))
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint="/auth")
# ----------------------------------------------------------------
# AUT DEPENDENCY: Get Current Session (JWT + DB lookup)
# URL : "/auth/session"
# Desc: "Get Current Session"
# ----------------------------------------------------------------
@router.get("/session")
def get_current_session(
    session: SessionContext = Depends(get_current_session)
):

    try:

        return {
            "status": "ok",
            "session": session.model_dump()
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint="/session")
# ----------------------------------------------------------------
# AUT DEPENDENCY: Get User Dependency
# URL : "/auth/user"
# Desc: "Get User"
# ----------------------------------------------------------------
@router.get("/dep/user")
def test_current_user(user=Depends(get_current_user)):

    try:

        return {
            "status": "ok",
            "user": user
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint="/auth/user")
# ----------------------------------------------------------------
# AUT DEPENDENCY: Get Permissions Dependency
# URL : "/auth/permission/admin"
# Desc: "Get User"
# ----------------------------------------------------------------
@router.get("/dep/permissions")
def test_permission_admin(
    request: Request,
    user=Depends(require_roles(["admin", "agent"]))
):

    try:

        return {
            "status": "ok",
            "message": "Permission granted",
            "user": user
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint="/auth/permission/admin")
# ----------------------------------------------------------------
# AUT DEPENDENCY: Get Permissions Dependency
# URL : "/auth/cookie-user"
# Desc: "Get User from cookies"
# ----------------------------------------------------------------
@router.get("/dep/cookie-user")
async def test_user_from_cookie(
    user=Depends(get_current_user_from_cookie)
):

    try:

        return {
            "status": "ok",
            "user_id": user.id,
            "email": user.email,
            "active": user.is_active
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint="/auth/cookie-user")
    # ----------------------------------------------------------------
# AUT DEPENDENCY: Get Permissions Dependency
# URL : "/auth/full-check"
# Desc: "/full-dependency-check"
# ----------------------------------------------------------------
@router.get("/dep/full-check")
def test_full_chain(
    request: Request,
    db: DBSession = Depends(get_db),
    session: SessionContext = Depends(get_current_session),
    user=Depends(get_current_user),
):

    try:

        return {
            "status": "ok",
            "request_has_user": hasattr(request.state, "user"),
            "session_id": session.session_id,
            "user": user,
            "db": str(type(db)),
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint="/auth/full-check")
