import jwt

from sqlalchemy.orm import Session as DBSession
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import Depends, HTTPException, Request, HTTPException
from fastapi.security import OAuth2PasswordBearer
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from app.core.auth.jwt import decode_token
from app.domains.sessions.models import Session
from app.domains.sessions.schemas import SessionContext
from app.domains.sessions.services import SessionService as AuthService
from app.db.sessions import get_db

templates = Jinja2Templates(directory="templates")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_session(
    request: Request,
    db: DBSession = Depends(get_db),
) -> SessionContext:
    token = request.headers.get("Authorization")

    if not token:
        raise HTTPException(status_code=401)

    payload = decode_token(token)
    session_id = payload.get("sid")  # 👈 IMPORTANT

    if not session_id:
        raise HTTPException(status_code=401, message="No session found!")

    session = (
        db.query(Session)
        .filter(
            Session.id == session_id,
            Session.is_active == True,
        )
        .first()
    )

    if not session:
        raise HTTPException(status_code=401, message="No session found!")

    return SessionContext(
        session_id=session.id,
        user_id=session.user_id,
        device_id=session.device_id,
        ip_address=session.ip_address,
        user_agent=session.user_agent,
        started_at=session.created_at,
    )


def get_current_user(request: Request):
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user

def require_permission(permission: str):
    def dependency(user=Depends(get_current_user)):
        if permission not in user["permissions"]:
            raise HTTPException(
                status_code=403,
                detail=f"Missing permission: {permission}"
            )
        return user
    return dependency
def require_roles(*roles: str):
    def dependency(user=Depends(get_current_user)):
        if user["role"] not in roles:
            raise HTTPException(
                status_code=403,
                detail=f"Required roles: {roles}"
            )
        return user
    return dependency 

async def get_current_user_from_cookie(request: Request, db: AsyncSession = Depends(get_db)):
    
    
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(
            status_code=307, 
            headers={"Location": "/chatbot/api/v1/assistant/admin-login"}
        )

    try:
        payload = decode_token(token) 
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")

        import uuid
        from app.domains.account_users.repository import UserRepository
        repo = UserRepository(db)
        user = await repo.get_by_id(uuid.UUID(user_id))
        
        if not user or not user.is_active:
            raise HTTPException(
                status_code=307,
                headers={"Location": "/chatbot/api/v1/assistant/admin-login"}
            )
        return user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=307,
            headers={"Location": "/chatbot/api/v1/assistant/admin-login"}
        )
