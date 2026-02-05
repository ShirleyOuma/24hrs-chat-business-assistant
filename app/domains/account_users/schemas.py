from pydantic import BaseModel, EmailStr
from uuid import UUID
from typing import List, Optional
from dataclasses import dataclass


class BulkUserIds(BaseModel):
    ids: List[UUID]
from pydantic import BaseModel
from typing import List

class UserContext(BaseModel):
    email: Optional[EmailStr] = None
    user_name: Optional[str] = None
    password: Optional[str] = None
    role_id: Optional[UUID] = None

    class Config:
        from_attributes = True
