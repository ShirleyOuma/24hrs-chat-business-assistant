import jwt

from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from typing import Dict
from app.core.settings import settings
from app.domains.auth.schemas import AccessTokenObj, RefreshTokenObj
JWT_SECRET = settings.JWT_SECRET
JWT_ALGORITHM = settings.JWT_ALGORITHM
ACCESS_TOKEN_TTL = settings.ACCESS_TOKEN_TTL # minutes
REFRESH_TOKEN_TTL = settings.REFRESH_TOKEN_TTL # 30 days in minutes


async def create_access_token(user, session_id: str) -> str:
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "sid": str(session_id),  # session binding
        "type": "access",
        "permissions": [p.code for p in getattr(user.role, "permissions", [])],
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_TTL),
        "iat": datetime.utcnow()
    }
    print("Access Token created Successfully")
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


async def create_refresh_token(session_id: str) -> str:
    payload = {
        "sid": str(session_id),
        "type": "refresh",
        "exp": datetime.utcnow() + timedelta(minutes=REFRESH_TOKEN_TTL),
        "iat": datetime.utcnow()
    }
    print("Refresh Token created Successfully")
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str, expected_type: str = "access") -> Dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])

        if payload.get("type") != expected_type:
            raise HTTPException(status_code=401, detail=f"Invalid token type: {expected_type}")

        exp_ts = payload.get("exp")
        if exp_ts and datetime.fromtimestamp(exp_ts, tz=timezone.utc) < datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="Token has expired")

        print("Token Decoded Successfully")

        if (expected_type == "access"):
            return payload

        else:
            return payload
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")




import hashlib
import secrets
from datetime import datetime, timedelta
from passlib.context import CryptContext

# bcrypt context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


REFRESH_TOKEN_TTL_DAYS = 14

def generate_refresh_token() -> str:
    return secrets.token_urlsafe(64)

def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def refresh_token_expiry():
    return datetime.utcnow() + timedelta(days=REFRESH_TOKEN_TTL_DAYS)




# Passlib context for argon2
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def hash_password(password: str) -> str:
    """
    Hash a password using argon2.
    """
    # no need to truncate
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against the argon2 hash.
    """
    return pwd_context.verify(plain_password, hashed_password)



