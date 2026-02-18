from typing import Optional, Any
from pydantic import BaseModel

class ServiceResponse(BaseModel):
    data: Optional[Any] = None,
    message: str = "Success",
    error: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    total: Optional[int] = None,
    status_code: int = 200,
