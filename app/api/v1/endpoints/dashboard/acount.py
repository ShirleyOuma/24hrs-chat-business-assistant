from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.sessions import get_db
from app.domains.accounts.models import Accounts
from app.domains.accounts.service import AccountsService

from app.utils.helpers import api_response, paginate
from app.core.auth.dependencies import require_roles

router = APIRouter(prefix="/account", tags=["Account, Accounts"])

# -------------------------
# Create Account
# -------------------------
@router.post("/new")
async def create_account(payload: dict,  db: AsyncSession = Depends(get_db), user=Depends(require_roles(["admin"]))):
    service = AccountsService(db)
    try:
        account = await service.create_account(payload)
        return api_response(data=account.__dict__, message="Account created successfully")
    except Exception as e:
        return api_response(data=None, message=str(e), status_code=400)
    except Exception as e:
        return api_response(data=None, message=f"Failed to Create account: {str(e)}", status_code=500)
        
    except ValueError as e:
        return api_response(
            message=str(e),
            status_code=400
        )


# -------------------------
# Get Account by ID
# -------------------------
@router.get("/get")
async def get_account(account_id: str, db: AsyncSession = Depends(get_db), user=Depends(require_roles(["admin", "agent"]))):
    try:
        service = AccountsService(db)
        account = await service.get_account(account_id)

        return api_response(
            data=account,
            message="Account retrieved successfully"
        )
    except Exception as e:
        return api_response(data=None, message=f"Failed to Create account: {str(e)}", status_code=500)
        

# -------------------------
# Get All Accounts (paginated)
# -------------------------
@router.get("/get-all")
async def get_accounts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: bool = Query(None),
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles(["admin", "agent"]))
):
    try:
        # Build filters
        filters = []
        if is_active is not None:
            from sqlalchemy import and_
            filters.append(Accounts.is_active == is_active)

        items, total = await paginate(db, Accounts, filters=filters, page=page, page_size=page_size)
        return api_response(
            data=[item.__dict__ for item in items],
            message="Accounts retrieved successfully",
            page=page,
            page_size=page_size,
            total=total
        )
    except Exception as e:
        return api_response(data=None, message=f"Failed to fetch accounts: {str(e)}", status_code=500)


# -------------------------
# Update Account
# -------------------------
@router.put("/update")
async def update_account(
    account_id: UUID,
    payload: dict,
    db: AsyncSession = Depends(get_db),
    user=Depends(require_roles(["admin", "agent"]))
):
    service = AccountsService(db)

    try:
        account = await service.update_account(account_id, payload)
        return api_response(
            data=account,
            message="Account updated successfully"
        )
    except Exception as e:
        return api_response(
            message=str(e),
            status_code=400
        )

# -------------------------
# Delete Account
# -------------------------
@router.delete("/clear")
async def delete_account(account_id: str, db: AsyncSession = Depends(get_db), user = Depends(require_roles(["admin", "agent"]))):
    service = AccountsService(db)
    try:
        await service.delete_account(account_id)
        return api_response(message="Account cleared successfully")
    except Exception as e:
        return api_response(data=None, message=str(e), status_code=404)

# -------------------------
# Delete Account
# -------------------------
@router.delete("/del")
async def delete_account(account_id: str, db: AsyncSession = Depends(get_db), user = Depends(require_roles(["admin", "agent"]))):
    service = AccountsService(db)
    try:
        deleted = await service.delete_account(account_id)
        return api_response(data={"deleted": deleted}, message="Account deleted successfully")
    except Exception as e:
        return api_response(data=None, message=str(e), status_code=404)



