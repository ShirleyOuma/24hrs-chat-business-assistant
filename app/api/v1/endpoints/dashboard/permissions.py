# -------------------------
# Standard API response helper
# -------------------------
import math

from fastapi import APIRouter, Depends, HTTPException, Request, Query, status  

from uuid import UUID
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.sessions import get_db
from app.domains.auth.services import PermissionService
from app.utils.helpers import api_response 

router = APIRouter(prefix="/permissions", tags=["Permissions"])


@router.get("/all", summary="List permissions with pagination")
async def list_permissions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    service = PermissionService(db)
    try:
        items, total = await service.get_permissions(page, page_size)
        return api_response(
            data=items,
            message="Permissions fetched successfully",
            page=page,
            page_size=page_size,
            total=total,
        )
    except Exception as e:
        return api_response(
            data=None,
            message=f"Failed to fetch permissions: {str(e)}",
            status_code=500
        )


@router.get("/", summary="Get a permission by ID")
async def get_permission(permission_id: UUID, db: AsyncSession = Depends(get_db)):
    service = PermissionService(db)
    try:
        permission = await service.get_permission(permission_id)
        if not permission:
            raise HTTPException(status_code=404, detail="Permission not found")
        return api_response(
            data=permission,
            message="Permission fetched successfully"
        )
    except Exception as e:
        return api_response(
            data=None,
            message=f"Failed to fetch permission: {str(e)}",
            status_code=500
        )


@router.post("/", status_code=status.HTTP_201_CREATED, summary="Create a new permission")
async def create_permission(payload: dict, db: AsyncSession = Depends(get_db)):
    service = PermissionService(db)
    try:
        permission = await service.create_permission(payload)
        return api_response(
            data=permission,
            message="Permission created successfully"
        )
    except Exception as e:
        return api_response(
            data=None,
            message=f"Failed to create permission: {str(e)}",
            status_code=400
        )


@router.put("/", summary="Update a permission by ID")
async def update_permission(permission_id: UUID, payload: dict, db: AsyncSession = Depends(get_db)):
    service = PermissionService(db)
    try:
        permission = await service.update_permission(permission_id, payload)
        return api_response(
            data=permission,
            message="Permission updated successfully"
        )
    except Exception as e:
        return api_response(
            data=None,
            message=f"Failed to update permission: {str(e)}",
            status_code=400
        )


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a permission by ID")
async def delete_permission(permission_id: UUID, db: AsyncSession = Depends(get_db)):
    service = PermissionService(db)
    try:
        await service.delete_permission(permission_id)

        return api_response(
            data={"deleted": deleted},
            message="Permission deleted successfully",
        )
    except Exception as e:
        return api_response(
            data=None,
            message=f"Failed to delete permission: {str(e)}",
            status_code=400
        )


@router.delete("/all", summary="Delete multiple permissions")
async def delete_multiple_permissions(ids: list[UUID], db: AsyncSession = Depends(get_db)):
    service = PermissionService(db)
    try:
        deleted_count = await service.delete_multiple_permissions(ids)
        return api_response(
            data={"deleted_count": deleted_count},
            message=f"{deleted_count} permission(s) deleted successfully"
        )
    except Exception as e:
        return api_response(
            data=None,
            message=f"Failed to delete permissions: {str(e)}",
            status_code=400
        )
