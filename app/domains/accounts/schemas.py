from pydantic import BaseModel, EmailStr
from typing import Optional, Dict


class AccountUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    phone_no: Optional[str] = None
    company_name: Optional[str] = None
    business_type: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    account_metadata: Optional[Dict] = None
    is_active: Optional[bool] = None

    model_config = {
        "extra": "forbid"  # 👈 prevents unknown fields
    }
