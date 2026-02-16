from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import DeclarativeMeta
import math

# -------------------------
# Generic async paginator
# -------------------------
async def paginate(
    session: AsyncSession,
    model: DeclarativeMeta,
    filters: Optional[list] = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list, int]:
    """
    Generic async pagination helper for SQLAlchemy 2.0
    """
    filters = filters or []
    offset = (page - 1) * page_size

    # Build base query
    query = select(model).where(*filters).offset(offset).limit(page_size)
    result = await session.execute(query)

    # Use unique() if there are eager-loaded collections
    try:
        items = result.unique().scalars().all()
    except Exception:
        items = result.scalars().all()

    # Total count
    count_query = select(func.count()).select_from(model).where(*filters)
    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    return items, page, total, page_size


from pydantic import BaseModel
from typing import Generic, TypeVar, Optional
from pydantic.generics import GenericModel

T = TypeVar("T")

class ApiResponse(GenericModel, Generic[T]):
    data: Optional[Any] = None,
    message: str = "Success",
    error: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    total: Optional[int] = None,
    status_code: int = 200

# -------------------------
# Standard API response helper
# -------------------------
def api_response(
    data: Optional[Any] = None,
    message: str = "Success",
    error: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    total: Optional[int] = None,
    status_code: int = 200,
) -> Dict[str, Any]:
    """
    Standardize API responses with optional pagination info.

    Args:
        data: main payload (list or dict)
        message: response message
        page: current page number
        page_size: page size
        total: total items
        status_code: HTTP status code

    Returns:
        dict: formatted API response
    """
    response = {
        "status": "success" if status_code < 400 else "error",
        "message": message,
        "data": data,
        "status_code": status_code
    }

    if page is not None and page_size is not None and total is not None:
        response["pagination"] = {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": math.ceil(total / page_size) if page_size else 1
        }

    return response
