
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from typing import  List, Optional
from uuid import UUID

class RolePermissionAssign(BaseModel):
    role_id: UUID
    permission_ids: List[UUID]

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    user_name: str
    role_id: UUID | None
    role: str | None
    is_active: bool

    class Config:
        from_attributes = True


class SessionResponse(BaseModel):
    id: UUID
    user_id: UUID
    ip_address: str | None
    user_agent: str | None
    created_at: datetime

    class Config:
        from_attributes = True

class AccessTokenObj(BaseModel):
    sub: str
    role: str
    sid: str
    type: str = "access"
    permissions: dict
    iat: datetime = Field(default_factory=datetime.utcnow)
    exp: datetime


class RefreshTokenObj(BaseModel):
    sid: str
    type: str = "refresh"
    iat: datetime = Field(default_factory=datetime.utcnow)
    exp: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds
    refresh_token: Optional[str]

class LoginResponse(BaseModel):
    user: UserResponse
    session: SessionResponse
    tokens: TokenResponse

class LoginPayload(BaseModel):
    email: str
    password: str
