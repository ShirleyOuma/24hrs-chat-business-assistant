"""
auth/middleware.py

Middleware to authenticate JWT and set current user in request.state.
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, Awaitable

from app.utils.helpers import api_response
from app.core.auth.jwt import decode_token
from app.domains.sessions.models import Session
from app.domains.account_users.models import UsersTable
from app.db.sessions import get_db


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Middleware that:
    - Reads Authorization header
    - Decodes JWT access token
    - Fetches session and user from DB
    - Sets request.state.user
    """

    def __init__(self, app):
        super().__init__(app)

        self.clean_list = [
                "/chatbot/api/v1/account",
                "/chatbot/api/v1/permissions",
                "/chatbot/api/v1/dash-admin",
                "/chatbot/api/v1/roles",
                "/chatbot/api/v1/tickets",
                "/chatbot/api/v1/tokens",
                "/chatbot/api/v1/roles",
            ]


    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable]):
        # Skip auth for public routes (login, signup, docs, etc.)
        print(f"[PATH] {request.url.path}")
        if not request.url.path.startswith("/templates/assets") or request.url.path.startswith("/chatbot/api/v1/auth") or request.url.path.startswith("/chatbot/api/v1/auth") or request.url.path.startswith("/chatbot/api/v1/dashboard") or request.url.path.startswith("/chatbot/api/v1/login") or request.url.path.startswith("/docs"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return JSONResponse({"detail": "Authorization header missing"}, status_code=401)
            return api_response(
                data=account,
                message="Authorization header missing",
                status_code=401
            )

        return await call_next(request)

        # Remove "Bearer " prefix if present
        token = auth_header.split(" ")[-1]

        try:
            # Decode JWT
            payload = decode_token(token)
            
            session_id = payload.get("sid")
            user_id = payload.get("sub")

            if not session_id or not user_id:
                raise HTTPException(status_code=401, detail="Token missing required claims")

            # Get async DB session
            async with get_db() as db:
                # Fetch session
                result = await db.execute(
                    select(Session).where(Session.id == session_id, Session.is_active == True)
                )
                session = result.scalars().first()
                if not session:
                    raise HTTPException(status_code=401, detail="Session not found or revoked")

                # Fetch user
                result = await db.execute(
                    select(UsersTable).where(UsersTable.id == user_id, UsersTable.is_active == True)
                )
                user = result.scalars().first()
                if not user:
                    raise HTTPException(status_code=401, detail="User not found or inactive")

                # Set user in request.state
                request.state.user = {
                    "id": str(user.id),
                    "email": user.email,
                    "user_name": user.user_name,
                    "role": user.role,
                    "permissions": [p.code for p in user.role.permissions] if user.role else []
                }

        except HTTPException as e:
            return JSONResponse({"detail": e.detail}, status_code=e.status_code)
            
        except Exception as e:
            return JSONResponse({"detail": f"Invalid token: {str(e)}"}, status_code=401)

        # Continue to next middleware or route
        response = await call_next(request)
        return response
