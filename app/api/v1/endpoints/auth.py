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
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.sessions import get_db
from app.utils.helpers import api_response

from app.domains.account_users.schemas import UserContext
from app.domains.account_users.schemas import BulkUserIds
from app.domains.account_users.service import UserService
from app.domains.auth.services import AuthService
from app.domains.auth.schemas import LoginResponse, LoginPayload

from app.core.auth.dependencies import require_permission
from app.core.auth.jwt import verify_password

router = APIRouter(prefix="/auth", tags=["Admin"])

@router.post("/login", response_model=LoginResponse)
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

        return res

    except HTTPException as e:
        raise e
    except Exception as e:
        raise e

@router.post("/refresh")
async def refresh_token(
    refresh_token: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
):
    try:

        auth = AuthService(db)

        return await auth.refresh(refresh_token)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))