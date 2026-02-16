from uuid import UUID

from app.db.sessions import get_db
from app.domains.auth.services import RefreshTokenService
from app.core.auth.dependencies import (require_roles, require_permission)

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/tokens", tags=["Refresh Tokens"])

@router.get("/all", summary="List all tokens with pagination")
async def list_tokens(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("ALL")),
    user=Depends(require_roles(["admin"]))
):
    service = RefreshTokenService(db)
    return await service.list_tokens(page, page_size)

@router.post("/")
async def create_token(
    user_id: UUID,
    token_hash: str,
    ttl_minutes: int = 60,
    db: AsyncSession = Depends(get_db),
):
    service = RefreshTokenService(db)
    return await service.create_token(user_id, token_hash, ttl_minutes)

@router.get("/active")
async def list_active_tokens(user_id: UUID, db: AsyncSession = Depends(get_db), user=Depends(require_roles(["ALL"]))):
    service = RefreshTokenService(db)
    return await service.list_active_tokens(user_id)

@router.patch("/revoke")
async def revoke_token(token_id: UUID, db: AsyncSession = Depends(get_db), user=Depends(require_roles(["ALL"]))):
    service = RefreshTokenService(db)
    try:
        await service.revoke_token(token_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.patch("/revoke-list")
async def revoke_multiple_tokens(token_ids: list[UUID], db: AsyncSession = Depends(get_db), user=Depends(require_roles(["admin"]))):
    service = RefreshTokenService(db)
    return await service.revoke_multiple_tokens(token_ids)

@router.delete("/{token_id}")
async def delete_token(token_id: UUID, db: AsyncSession = Depends(get_db), user=Depends(require_roles(["ALL"]))):
    service = RefreshTokenService(db)
    try:
        await service.delete_token(token_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/")
async def delete_multiple_tokens(token_ids: list[UUID], db: AsyncSession = Depends(get_db), user=Depends(require_roles(["admin", "agent"]))):
    service = RefreshTokenService(db)
    return await service.delete_multiple_tokens(token_ids)
