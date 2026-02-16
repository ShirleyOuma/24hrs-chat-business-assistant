# app/api/v1/endpoints/roles.py
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.sessions import get_db
from app.domains.auth.services import RoleService, RolePermissionService
from app.domains.auth.schemas import RolePermissionAssign
from app.core.auth.dependencies import require_roles
from app.core.auth.dependencies import (require_permission, require_roles)

from app.utils.helpers import api_response

router = APIRouter(prefix="/roles", tags=["Roles"])

@router.get("/all", summary="List roles with pagination")
async def list_roles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user=Depends(require_roles(["admin"])),
    db: AsyncSession = Depends(get_db)
):
    service = RoleService(db)
    return await service.get_roles(page, page_size)


@router.get("/")
async def get_role(role_id: UUID, 
user=Depends(require_roles(["admin"])),
db: AsyncSession = Depends(get_db)):
    service = RoleService(db)
    try:
        return await service.get_role(role_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_role(
payload: dict, 
user=Depends(require_roles(["admin"])),
db: AsyncSession = Depends(get_db)):
    service = RoleService(db)
    try:
        return await service.create_role(payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/")
async def update_role(role_id: UUID, payload: dict, user=Depends(require_roles(["admin"])), db: AsyncSession = Depends(get_db)):
    service = RoleService(db)
    try:
        return await service.update_role(role_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(role_id: UUID, user=Depends(require_roles(["admin"])), db: AsyncSession = Depends(get_db)):
    service = RoleService(db)
    try:
        await service.delete_role(role_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/permissions")
async def list_role_permissions(role_id: UUID,user=Depends(require_roles(["admin"])), db: AsyncSession = Depends(get_db)):
    service = RoleService(db)
    return await service.list_permissions(role_id)


@router.get("/by-permission")
async def list_roles_by_permission(permission_id: UUID, user=Depends(require_roles(["admin"])),  db: AsyncSession = Depends(get_db)):
    service = RoleService(db)
    return await service.list_roles_by_permission(permission_id)


@router.post(
    "/permissions",
    summary="Assign permissions to a role",
    status_code=status.HTTP_200_OK,
)
async def assign_permissions_to_role(
    payload: RolePermissionAssign,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles(["admin"])),
):
    service = RolePermissionService(db)

    try:
        role = await service.assign_permissions_to_role(
            role_id=payload.role_id,
            permission_ids=payload.permission_ids
        )

        return api_response(
            data={
                "role_id": role.id,
                "role_name": role.name,
                "permissions": [
                    {"id": p.id, "code": p.code}
                    for p in role.permissions
                ],
            },
            message="Permissions assigned successfully",
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))



@router.put("/permissions", summary="Replace role permissions")
async def replace_role_permissions(
    role_id: UUID,
    payload: RolePermissionAssign,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles(["admin"])),
):
    service = RolePermissionService(db)

    try:
        role = await service.assign_permissions_to_role(
            role_id=payload.role_id,
            permission_ids=payload.permission_ids,
        )

        return api_response(
            data={
                "role_id": role.id,
                "role_name": role.name,
                "permissions": [
                    {"id": p.id, "code": p.code}
                    for p in role.permissions
                ],
            },
            message="Permissions updated successfully",
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete(
    "/permissions",
    summary="Clear role permissions"
)
async def clear_role_permissions(
    role_id: UUID,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles(["admin"])),
):
    service = RolePermissionService(db)
    role = await service.clear_permissions(role_id)
    return {"message": "Permissions cleared", "role": role}
