# app/db/session.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.settings import settings

class Base(DeclarativeBase):
    pass

# Async engine: use PostgreSQL for production, SQLite for dev
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,  # logs SQL queries
    future=True,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=1800,
    connect_args={
        "statement_cache_size": 0,  # 🔥 REQUIRED FIX
        "server_settings": {
            "search_path": "public"
        }
    }
)

# Async session factory
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Dependency for FastAPI routes
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
