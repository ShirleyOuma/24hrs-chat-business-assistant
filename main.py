import asyncio
import signal

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# ---------------------------------------------------
# DATABASE
# (# Async SQLAlchemy engine)
# ---------------------------------------------------
from app.db.base import Base
from app.db.sessions import engine  

# ---------------------------------------------------
# ENDPOINTS
# (# Async SQLAlchemy engine)
# ---------------------------------------------------
# Public
from app.api.v1.endpoints.templates.main import router as router_tmp
# Private / Dashboard
from app.api.v1.endpoints.dashboard.users import router as router_users
from app.api.v1.endpoints.dashboard.acount import  router as router_ac
from app.api.v1.endpoints.dashboard.tokens import router as router_tkn
from app.api.v1.endpoints.dashboard.roles import router as router_rls
from app.api.v1.endpoints.dashboard.auth import router as router_auth
from app.api.v1.endpoints.dashboard.tickets import router as router_tks
from app.api.v1.endpoints.dashboard.permissions import router as router_pms
# Websockets 
from app.api.v1.websockets.agent import router as  ws_agent_router
from app.api.v1.websockets.client import router as  ws_client_router   

# ---------------------------------------------------
# MIDDLEWARE
# (# Endpoints Auth)
# ---------------------------------------------------
from app.core.middleware.auth import AuthMiddleware

# -----------------------------
# Lifespan context
# -----------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    try:
        async with engine.begin() as conn:
            # Test DB connection
            await conn.run_sync(lambda sync_conn: None)
        print("[INFO] [DB] Connected successfully")
        print("[INFO] [Server] Starting...")
    except Exception as e:
        print(f"[ERROR] [DB] Failed to connect: {e}")
        raise e  # Stop app if DB fails

    yield  # This is where the app runs

    # ------------------
    # Shutdown
    # ------------------
    
    # ----------------
    # Setup graceful shutdown
    # ----------------
    shutdown_event = asyncio.Event()

    def stop_signal(*args):
        print("[INFO] Received stop signal, shutting down...")
        shutdown_event.set()

    # Register Ctrl+C and SIGTERM
    loop = asyncio.get_event_loop()
    loop.add_signal_handler(signal.SIGINT, stop_signal)
    loop.add_signal_handler(signal.SIGTERM, stop_signal)
    # logger.info("[DB] Connection pool closed")

    try:
        # Yield control to the app
        yield
        # Wait until shutdown_event is triggered (optional)
        await shutdown_event.wait()
    finally:
        # --- Shutdown ---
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
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
app.include_router(router=router_auth   , prefix=BASE_URL)  
# app.include_router(hl_api_router, prefix=BASE_URL)  # heath 
# app.include_router(tk_api_router, prefix=BASE_URL)  # tickets
# app.include_router(usr_auth_router, prefix=BASE_URL)  # authentication 