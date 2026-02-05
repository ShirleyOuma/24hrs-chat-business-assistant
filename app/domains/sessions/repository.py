import hashlib
import uuid
from datetime import datetime
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.sessions.models import Session

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

class SessionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: Session):
        
        session = Session(
                id=data.id,
                user_id=data.user_id,
                refresh_token_hash=data.refresh_token_hash,
                user_agent=data.user_agent,
                ip_address=data.ip_address,
                expires_at=data.expires_at,
                last_seen_at=data.last_seen_at
            )

        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session


    async def update_refresh_token_hash(
        self, session_id: uuid.UUID, new_hash: str
    ):
        """
        Update the refresh token hash for a given session.
        Returns the updated session.
        """
        try:
            # 1️⃣ Fetch the session
            stmt = select(Session).where(Session.id == session_id)
            result = await self.db.execute(stmt)
            session = result.scalar_one_or_none()

            if not session:
                raise ValueError("Session not found")

            # 2️⃣ Update the hash
            session.refresh_token_hash = new_hash
            # session.update_data = datetime.now()

            # 3️⃣ Commit changes
            await self.db.commit()
            await self.db.refresh(session)

            return session

        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(f"Database error: {str(e)}")


    async def get_by_user_id(self, user_id: uuid.UUID):
        stmt = (
            select(Session)
            .where(
                Session.user_id == user_id,
                Session.is_active.is_(True),
            )
            .order_by(desc(Session.created_at))
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()


    async def get_by_session_id(self, id: uuid.UUID):
        stmt = (
            select(Session)
            .where(
                Session.id == id,
                Session.is_active.is_(True),
            )
            .order_by(desc(Session.created_at))
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()


    async def get_by_refresh_token(self, refresh_token: str):
        stmt = select(Session).where(Session.refresh_token_hash == refresh_token, Session.is_active == True)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()


    async def revoke(self, session_id: str):
        stmt = select(Session).where(Session.id == session_id)
        result = await self.db.execute(stmt)
        session = result.scalar_one_or_none()
        if not session:
            return False
        session.revoke()
        await self.db.commit()
        return True
    
    
    async def keep_latest_and_revoke_others(
        self,
        user_id: uuid.UUID,
    ):
        # 1️⃣ Get latest active session
        stmt_latest = (
            select(Session)
            .where(
                Session.user_id == user_id,
                Session.is_active.is_(True),
            )
            .order_by(Session.created_at.desc())
            .limit(1)
        )

        result = await self.db.execute(stmt_latest)
        latest_session = result.scalar_one_or_none()

        if not latest_session:
            return None

        # 2️⃣ Revoke all OTHER sessions
        stmt_revoke = (
            update(Session)
            .where(
                Session.user_id == user_id,
                Session.id != latest_session.id,
                Session.is_active.is_(True),
            )
            .values(is_active=False)
        )

        await self.db.execute(stmt_revoke)
        await self.db.commit()

        # 3️⃣ Refresh and return latest
        await self.db.refresh(latest_session)
        return latest_session

    async def cleanup_expired(self):
        stmt = select(Session).where(Session.expires_at < datetime.utcnow(), Session.is_active == True)
        result = await self.db.execute(stmt)
        for session in result.scalars().all():
            session.revoke()
        await self.db.commit()
        return True
