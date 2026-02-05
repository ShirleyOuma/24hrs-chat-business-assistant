import uuid
from typing import List, Dict, Any
from datetime import datetime, timedelta
from fastapi import HTTPException, Request

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.helpers import api_response
from app.core.auth.jwt import create_access_token, create_refresh_token

from app.domains.sessions.repository import SessionRepository
from app.domains.sessions.models import Session as SessionTable
from app.domains.account_users.repository import UserRepository

class SessionService:
    def __init__(self, db: AsyncSession):
        self.repo = SessionRepository(db)

    # -------------------------
    # Create session
    # -------------------------
    async def create_session(self, user: dict, req: Request) -> Dict[str, Any]:
        try:

            old_session = await self.repo.get_by_user_id(user.id)

            if(old_session):
                # Create access token & refresh token
                tokens = await self.refresh_tokens(old_session.id, user)

                access_token=tokens["access_token"]
                refresh_token=tokens["refresh_token"]

                _session = await self.repo.update_refresh_token_hash(old_session.id, refresh_token)
                
                session = {"data": _session, "access_token": access_token, "refresh_token": refresh_token}

                return session
            
            session_id = uuid.uuid4()

            # Create access token bound to session
            access_token = await create_access_token(user=user, session_id=session_id)

            # Create refresh token
            refresh_token = await create_refresh_token(session_id)

            payload = SessionTable(
                id=session_id,
                user_id=user.id,
                refresh_token_hash=refresh_token,
                user_agent=req.headers.get("user-agent"),
                ip_address= req.client.host if req.client else None,
                expires_at=datetime.utcnow() + timedelta(days=1),
                last_seen_at=datetime.now(),
            )

            _session = await self.repo.create(payload)

            # return api_response(
            #     data=session,
            #     message="Session created",
            #     status_code=201
            # )

            new_session = {"data": _session, "access_token": access_token, "refresh_token": refresh_token}
            
            return new_session

        except (SQLAlchemyError, RuntimeError) as e:
            return api_response(message=f"Failed to create session: {str(e)}", status_code=500)

    # -------------------------
    # Get session by ID
    # -------------------------
    async def get_session(self, session_id: uuid.UUID):
        try:
            session = await self.repo.get_by_id(session_id)
            if not session:
                return api_response(message="Session not found", status_code=404)

            return api_response(data=session)
        except (SQLAlchemyError, RuntimeError) as e:
            return api_response(message=f"Failed to fetch session: {str(e)}", status_code=500)

    # -------------------------
    # Get sessions (paginated)
    # -------------------------
    async def get_sessions(
        self,
        page: int,
        page_size: int,
        user_id: uuid.UUID | None = None,
        active_only: bool | None = None
    ):
        try:
            items, total = await self.repo.get_all(
                page=page,
                page_size=page_size,
                user_id=user_id,
                active_only=active_only
            )

            return api_response(
                data=items,
                page=page,
                page_size=page_size,
                total=total
            )
        except (SQLAlchemyError, RuntimeError) as e:
            return api_response(message=f"Failed to fetch sessions: {str(e)}", status_code=500)

    # -------------------------
    # Revoke one session
    # -------------------------
    async def revoke_session(self, session_id: uuid.UUID):
        try:
            revoked = await self.repo.revoke(session_id)
            if not revoked:
                return api_response(message="Session not found or already revoked", status_code=404)

            return api_response(message="Session revoked")
        except (SQLAlchemyError, RuntimeError) as e:
            return api_response(message=f"Failed to revoke session: {str(e)}", status_code=500)

    # -------------------------
    # Revoke many sessions
    # -------------------------
    async def revoke_sessions(self, ids: List[uuid.UUID]):
        try:
            count = await self.repo.revoke_many(ids)
            return api_response(
                message=f"{count} sessions revoked",
                data={"revoked": count}
            )
        except (SQLAlchemyError, RuntimeError) as e:
            return api_response(message=f"Failed to revoke sessions: {str(e)}", status_code=500)

    # -------------------------
    # Revoke all sessions for a user
    # -------------------------
    async def revoke_user_sessions(self, user_id: uuid.UUID):
        try:
            count = await self.repo.revoke_user_sessions(user_id)
            return api_response(
                message=f"{count} sessions revoked for user",
                data={"revoked": count}
            )
        except (SQLAlchemyError, RuntimeError) as e:
            return api_response(message=f"Failed to revoke user sessions: {str(e)}", status_code=500)

    # -------------------------
    # Refresh Token
    # -------------------------
    async def refresh_tokens(self, id: str, user: dict):
        session = await self.repo.get_by_session_id(id)
        if not session or not session.is_active:
            raise HTTPException(status_code=401, detail="Invalid or revoked refresh token")

        # Revoke old refresh token (rotation)
        await self.repo.keep_latest_and_revoke_others(str(session.id))

        # Issue new pair
        new_refresh = await create_refresh_token(str(session.id))
        new_access = await create_access_token(user=user, session_id=str(session.id))

        # Save new refresh token in session
        await self.repo.update_refresh_token_hash(session_id=session.id, new_hash=new_refresh)

        return {"access_token": new_access, "refresh_token": new_refresh}

    # -------------------------
    # enforce single session
    # -------------------------
    async def enforce_single_session(self, user_id: uuid.UUID):
        return await self.repo.keep_latest_and_revoke_others(user_id)