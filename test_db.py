# test_db.py
import asyncio
from app.db.sessions import engine
from app.db.base import Base

async def init_db():
    async with engine.begin() as conn:
        # Create tables
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(init_db())
print("✅ Database tables created successfully")
