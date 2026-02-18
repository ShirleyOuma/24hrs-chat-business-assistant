from uuid import UUID
from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
    Body
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.sessions import get_db
from app.utils.helpers import api_response
from app.domains.account_users.schemas import UserContext
from app.domains.account_users.schemas import BulkUserIds
from app.domains.account_users.service import UserService
from app.core.auth.dependencies import (require_permission, require_roles)
from app.core.auth.jwt import verify_password

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/all/admin", summary="List users with pagination and filters")
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    # is_active: Optional[bool] = None,
    # role_id: Optional[UUID] = None,
    # email: Optional[str] = None,
    _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["admin"])),
    db: AsyncSession = Depends(get_db),
):
    service = UserService(db)

    try:
        users, total = await service.get_users(
            page=page,
            page_size=page_size,
            # is_active=is_active,
            # role_id=role_id,
            # email=email,
        )

        return api_response(
            data=users,
            page=page,
            page_size=page_size,
            total=total,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/get/admin", summary="Get user by ID")
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["ALL"])),
):
    service = UserService(db)

    try:
        user = await service.get_user(user_id)
        return api_response(data=user)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/get/profile", summary="Get user by ID")
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["ALL"])),
):
    service = UserService(db)

    try:
        user = await service.get_user(user_id)
        return api_response(data=user)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/get-all/admin", summary="List users with filters and pagination")
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    role_id: Optional[UUID] = Query(None),
    email: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["admin", "agent"])),
):
    service = UserService(db)
    try:
        users, total = await service.get_users_filtered(
            page=page,
            page_size=page_size,
            is_active=is_active,
            role_id=role_id,
            email=email,
        )

        return api_response(
            data=users,
            page=page,
            page_size=page_size,
            total=total,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/new/admin", status_code=status.HTTP_201_CREATED, summary="Create user")
async def create_user(
    payload: UserContext,
    db: AsyncSession = Depends(get_db),
    _usr = Depends(require_roles(["admin"])),
):
    service = UserService(db)
    user_inputs = UserContext(
            email = payload.user_name,
            user_name = payload.user_name,
            password = payload.password,
            role_id = payload.role_id
    )


    try:
        user = await service.create_user(payload)
        return api_response(
            data=user,
            message="User created successfully",
            status_code=201,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put(
    "/admin",
    summary="Update user",
    status_code=status.HTTP_200_OK,
)
async def update_user(
    user_id: UUID = Query(..., description="User ID"),
    payload: UserContext = Body(...),
    db: AsyncSession = Depends(get_db),
    _usr = Depends(require_roles(["admin"])),
):
    service = UserService(db)

    try:
        user = await service.update_user(user_id, payload)
        return api_response(
            data=user,
            message="User updated successfully",
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

        
@router.put(
    "/",
    summary="Update user",
    status_code=status.HTTP_200_OK
)
async def update_user(
    user_id: UUID = Query(..., description="User ID"),
    payload: UserContext = Body(...),
    db: AsyncSession = Depends(get_db),
    _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["admin", "agent"])),
):
    service = UserService(db)

    try:
        user = await service.update_user(user_id, payload)
        return api_response(
            data=user,
            message="User updated successfully",
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/change-password", summary="Change user password")
async def change_password(
    user_id: UUID,
    new_password: str,
    old_password: str,
    db: AsyncSession = Depends(get_db),
    _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["ALL"])),
):
    service = UserService(db)

    try:
        await service.change_password(
            user_id=user_id,
            new_password=new_password,
            old_password=old_password
        )

        return api_response(message="Password updated successfully")

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/", status_code=status.HTTP_204_NO_CONTENT, summary="Delete user")
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _usr=Depends(require_permission("USER_UPDATE")),
    _dep=Depends(require_roles(["ALL"])),
):
    service = UserService(db)

    try:
        await service.delete_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch(
    "/toggle-active",
    summary="Enable or disable a user account"
)
async def toggle_user_active(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _dep = Depends(require_permission("USER_UPDATE"))
):
    service = UserService(db)
    try:
        data = await service.toggle_user_active(user_id)
        return api_response(
            data=data,
            message="User status updated successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch(
    "/toggle-active/list/admin",
    summary="Toggle active status for multiple users"
)
async def toggle_users_active(
    payload: BulkUserIds,
    db: AsyncSession = Depends(get_db),
    # _dep = Depends(require_permission("USER_UPDATE")),
    _usr = Depends(require_roles(["admin"])),
):
    service = UserService(db)
    try:
        result = await service.toggle_users_active(payload.ids)
        return api_response(
            data=result,
            message="Users status updated successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete(
    "/",
    summary="Delete user"
)
async def delete_users(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    _usr = Depends(require_roles(["admin"])),
    _dep = Depends(require_permission("USER_DELETE")),
):
    service = UserService(db)
    try:
        result = await service.delete_user(user_id)
        return api_response(
            data=result,
            message="Users deleted successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete(
    "/all/admin",
    summary="Delete multiple users",
)
async def delete_users(
    payload: BulkUserIds,
    db: AsyncSession = Depends(get_db),
    _usr = Depends(require_roles(["admin"])),
):
    service = UserService(db)
    try:
        result = await service.delete_users(payload.ids)
        return api_response(
            data=result,
            message="Users deleted successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))