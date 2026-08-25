import os
import asyncio
import signal
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

# DATABASE
from app.db.base import Base
from app.db.sessions import engine

# ENDPOINTS
from app.api.v1.endpoints.templates.main import router as router_tmp
from app.api.v1.endpoints.dashboard.users import router as router_users
from app.api.v1.endpoints.dashboard.acount import router as router_ac
from app.api.v1.endpoints.dashboard.tokens import router as router_tkn
from app.api.v1.endpoints.dashboard.roles import router as router_rls
from app.api.v1.endpoints.dashboard.auth import router as router_auth
from app.api.v1.endpoints.dashboard.tickets import router as router_tks
from app.api.v1.endpoints.dashboard.permissions import router as router_pms
from app.api.v1.websockets.agent import router as ws_agent_router
from app.api.v1.websockets.client import router as ws_client_router
from app.core.health_checks import router as router_health

os.environ['TZ'] = 'Africa/Nairobi'

# -----------------------------
# Lifespan context
# -----------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("[INFO] [DB] Connected successfully")
        print("[INFO] [Server] Starting...")
    except Exception as e:
        print(f"[ERROR] [DB] Failed to connect: {e}")
        raise e

    yield  # app runs here

    print("[INFO] Closing DB engine...")
    print("[INFO] [Server] Shutdown complete")


# -----------------------------
# FastAPI initialization
# -----------------------------
app = FastAPI(
    title="AI Chatbot API",
    version="1.0.0",
    description="Production-ready FastAPI chatbot backend",
    lifespan=lifespan
)

# Silence favicon 404
@app.get("/favicon.ico")
async def favicon():
    return Response(status_code=204)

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
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Routers
# -----------------------------
BASE_URL = "/chatbot/api/v1"

app.include_router(ws_client_router, prefix=BASE_URL)
app.include_router(ws_agent_router, prefix=BASE_URL)
app.include_router(router=router_ac, prefix=BASE_URL)
app.include_router(router=router_users, prefix=BASE_URL)
app.include_router(router=router_tkn, prefix=BASE_URL)
app.include_router(router=router_tks, prefix=BASE_URL)
app.include_router(router=router_pms, prefix=BASE_URL)
app.include_router(router=router_rls, prefix=BASE_URL)
app.include_router(router=router_tmp, prefix=BASE_URL)
app.include_router(router=router_auth, prefix=BASE_URL)
app.include_router(router=router_health, prefix=BASE_URL)