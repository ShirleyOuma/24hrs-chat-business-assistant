# CACHE FEATURES 
# In-memory cache first:
#     - Avoids Redis calls for active sessions.
#     - Great for high-throughput systems.

# Redis as persistent store:
#     - Restores previous conversation if the user disconnects/reconnects.

# SessionState abstraction:
#     - All context, collected slots, workflow steps, and tone info live in SessionState.
#     - Makes downstream routing deterministic.

# WebSocket feedback:
#     - Differentiates new vs returning users.
#     - Can be expanded to include language menus, branding, etc.
#     - Async-ready:
#     - Uses await for Redis I/O.
#     - Non-blocking for multiple clients.

# How it fits into the pipeline
#     User Input
#     ↓
#     load_or_create_session(client_id)
#     ↓
#     SessionState Manager (tone, context, steps)
#     ↓
#     EventRouter (event type detection)
#     ↓
#     SystemIntentsLogic | BusinessIntentsLogic | WorkflowIntentsLogic
#     ↓
#     detect_and_prepare_intent (scoped)
#     ↓
#     Slot Flow / Conditional Engine
#     ↓
#     Tone Engine | Policy & Compliance Engine | Experiments
#     ↓
#     RAG Engine | Fallback LLM
#     ↓
#     Prompt Builder → LLM Clients
#     ↓
#     Response Builder → Ticket / Agent
#     ↓
#     Analytics / Event Bus
#     ↓
#     USER RESPONSE

from typing import Dict
from uuid import UUID

from app.domains.event_bus.session import SessionState
from app.domains.sessions.redis import RedisServices
from app.db.sessions import get_db

async def load_or_create_session(
    client_id: str,
    sessions: Dict[str, SessionState],
    websocket
) -> SessionState:
    """
    Load an existing session from Redis or create a new one for a client.

    Responsibilities:
    -----------------
    1. Check if a session exists in in-memory `sessions` cache.
    2. If not, attempt to load it from Redis.
    3. If found, restore session_state from Redis.
    4. Otherwise, initialize a new SessionState.
    5. Send welcome / continuation messages via websocket.
    6. Store session_state back into in-memory sessions cache.

    Args:
        client_id (str): Unique client identifier.
        sessions (Dict[str, SessionState]): In-memory session cache.
        websocket: WebSocket connection to communicate with client.

    Returns:
        SessionState: The loaded or newly created session state.
    """

    # ----------------------------------------
    # 1️⃣ Database & Redis access
    # ----------------------------------------
    db = get_db()  # SQL DB access for analytics, persistence
    redis = RedisServices(db=db)  # Redis cache for session persistence

    # ----------------------------------------
    # 2️⃣ Check in-memory cache first
    # ----------------------------------------
    session_state = sessions.get(client_id)
    if session_state is None:
        session_state = SessionState()  # Initialize new session state

    # ----------------------------------------
    # 3️⃣ Attempt Redis load
    # ----------------------------------------
    stored = await redis.load_session(client_id)
    if stored:
        session_state.restore(stored)  # Restore all previous conversation context
        await websocket.send(
            client_id,
            "🔄 Welcome back! Continuing your conversation."
        )
    else:
        # ----------------------------------------
        # 4️⃣ New session welcome message
        # ----------------------------------------
        await websocket.send(
            client_id,
            (
                "👋 Hi! I'm your AI Business Assistant. I am here to help. "
                "If I can't, I'll transfer you to a Customer Support Agent.\n"
                "Please type 'help' if you need guidance."
            )
        )

    # ----------------------------------------
    # 5️⃣ Save in-memory cache for fast lookup
    # ----------------------------------------
    sessions[client_id] = session_state

    return session_state
