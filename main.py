import asyncio
import signal

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.db.base import Base
from app.db.sessions import engine  # Async SQLAlchemy engine

from app.api.v1.endpoints.users import router as router_users
from app.api.v1.endpoints.acount import  router as router_ac
from app.api.v1.endpoints.tokens import router as router_tkn
from app.api.v1.endpoints.permissions import router as router_pms 
from app.api.v1.endpoints.roles import router as router_rls
from app.api.v1.templates.main import router as router_tmp
from app.api.v1.endpoints.auth import router as router_auth
from app.api.v1.endpoints.tickets import router as router_tks
from app.api.v1.websockets.agent import router as  ws_agent_router
from app.api.v1.websockets.client import router as  ws_client_router

from app.core.auth.middleware import AuthMiddleware

# -----------------------------
# Database cleanup
# -----------------------------
async def close_engine():
    """Close database connection pool"""
    await engine.dispose()

# -----------------------------
# Lifespan context
# -----------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    print("[INFO] [Server] Starting...")
    try:
        async with engine.begin() as conn:
            # Test DB connection
            await conn.run_sync(lambda sync_conn: None)
        print("[INFO] [DB] Connected successfully")
    except Exception as e:
        print(f"[ERROR] [DB] Failed to connect: {e}")
        raise e  # Stop app if DB fails

    # ----------------
    # Setup graceful shutdown handlers
    # ----------------
    shutdown_event = asyncio.Event()

    def stop_signal(*args):
        print("[INFO] Received stop signal, shutting down...")
        shutdown_event.set()

    # Register Ctrl+C and SIGTERM (Windows may not support this)
    loop = asyncio.get_event_loop()
    try:
        loop.add_signal_handler(signal.SIGINT, stop_signal)
        loop.add_signal_handler(signal.SIGTERM, stop_signal)
    except NotImplementedError:
        # Windows doesn't support signal handlers in asyncio
        pass

    # ← SINGLE YIELD - App runs here
    yield

    # --- Shutdown ---
    print("[INFO] [Server] Shutting down...")
    print("[INFO] Closing DB engine...")
    await close_engine()
    print("[INFO] [Server] Shutdown complete")

# -----------------------------
# FastAPI initialization
# -----------------------------
app = FastAPI(
    title="AI Chatbot API",
    version="1.0.0",
    description="Production-ready FastAPI chatbot backend",
    lifespan=lifespan  # lifespan handler
)


# -----------------------------
# Mount static directories
# -----------------------------
app.mount(
  "/templates/assets",
  StaticFiles(directory="templates/assets"),
  name="assets"
)

# -----------------------------
# CORS
# -----------------------------
# CORS - Proper Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://0.0.0.0:8000",
    ],  # Specific origins only
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  
    allow_headers=["Content-Type", "Authorization", "Accept"],  
    
)

# Add session middleware
# app.add_middleware(AuthMiddleware)

# -----------------------------
# Base URL and routers
# -----------------------------
BASE_URL = "/chatbot/api/v1"

# API routers
app.include_router(ws_client_router, prefix=BASE_URL)  # Chat
app.include_router(ws_agent_router, prefix=BASE_URL)  # Websocket

# API routers
app.include_router(router=router_ac, prefix=BASE_URL)  # Account info routes
app.include_router(router=router_users, prefix=BASE_URL)  # Users routes
app.include_router(router=router_tkn, prefix=BASE_URL)  # tokens auth
app.include_router(router=router_tks, prefix=BASE_URL)  # tickets auth routes
app.include_router(router=router_pms, prefix=BASE_URL)  # permissions for roles routes
app.include_router(router=router_rls, prefix=BASE_URL)  # roles for users routes
app.include_router(router=router_tmp, prefix=BASE_URL)
app.include_router(router=router_auth, prefix=BASE_URL)
