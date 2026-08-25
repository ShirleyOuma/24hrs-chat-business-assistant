from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.sessions import get_db
from app.utils.helpers import api_response 

router = APIRouter(prefix="/health", tags=["Health"]) 


@router.get("")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return api_response(
            message="Service is healthy",
            data={"database": "ok"},
        )
    except Exception:
        return api_response(
            message="Database unavailable",
            data={"database": "down"},
            status_code=503,
        )
