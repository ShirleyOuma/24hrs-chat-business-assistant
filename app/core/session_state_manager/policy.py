# 🎯 Objectives
# The persistence policy must:
    # Prevent stale sessions
    # Protect against infinite loops
    # Support stateless horizontal scaling
    # Enable graceful recovery
    # Be policy-driven, not hardcoded
    # Comply with enterprise data minimization principles

# 🧱 Conversation State Scope
    # Persisted State (Allowed)

# Stored per session_id:

# SessionState
# ├── session_id
# ├── user_id (optional / hashed)
# ├── active_intent
# ├── workflow_step
# ├── slots (key → value)
# ├── confirmation_state
# ├── language
# ├── tone
# ├── last_user_message
# ├── last_system_message
# ├── repeat_counter
# ├── abuse_counter
# ├── created_at
# ├── last_updated_at
# ├── ttl_expiry

# Explicitly NOT Persisted

# ❌ Raw audio
# ❌ Full message history
# ❌ PII beyond hashed identifiers
# ❌ Model internal chain-of-thought

# ⏱️ TTL (Time-To-Live) Policy
# Default TTLs (Configurable)
# Session Type	TTL	Reason
# Active conversation	30 minutes	Natural user pause
# Awaiting confirmation	10 minutes	Avoid blocking
# Workflow mid-step	20 minutes	Recoverable
# Idle / fallback	5 minutes	Cleanup fast
# Abuse flagged	2 minutes	Rapid eviction
SESSION_TTL_POLICY = {
    "active": 3600,
    "confirmation": 600,
    "workflow": 1200,
    "idle": 300,
    "abuse": 120,
}


# TTL resets on user input, not system output.

# 🧹 Eviction Strategy
# 1️⃣ Passive Eviction (Primary)
    # TTL expiration
    # Redis / Cache auto-eviction
    # Zero CPU overhead

# 2️⃣ Active Eviction (Guard-Triggered)
# Triggered by ConversationGuard:
    # Condition	Action
    # Repeat loop detected	Reset workflow
    # Abuse threshold reached	Evict session
    # Invalid state detected	Hard reset
    # Slot corruption	Reset slots only

# 🔁 Eviction Levels
# ----------------------------------------
# Level	         |   Description
# ----------------------------------------
# Soft Reset	 |   Clear workflow + slots
# Session Reset	 |   New session_id
# Hard Eviction	 |   Full purge
# Ban Cooldown	 |   Short TTL lockout

# Recovery   Policy
# Recoverable Scenarios
    # ✔ Page refresh
    # ✔ Network drop
    # ✔ App restart
    # ✔ Load balancer switch

# Recovery Rules:
    # If ttl_expiry > now: resume session

    # If expired but < 2× TTL: soft restore

    # If expired > 2× TTL: new session

    # If expired:
    #  ├── within grace window → resume
    #  └── beyond grace → reset

# 🔐 Consistency & Safety Rules

    # Single writer per session

    # Atomic updates only

    # Versioned state updates

    # State schema validated on load

    # Invalid state = auto reset

# 🧠 Integration Points
    # SessionStateManager
        # Owns TTL

        # Refreshes on user input

        # Persists minimal state only

    # ConversationGuard
        # Triggers forced eviction

        # Escalates abuse / loops

        # Overrides TTL if needed

    # WorkflowExecutor

        # Depends on persisted step

        # Must tolerate soft resets

    # System Logic

        # Never mutates TTL directly

        # Requests resets via state manager




# 🧩 Example Lifecycle
#     User message
#     ↓
#     SessionStateManager.load()
#     ↓
#     ConversationGuard.check()
#     ↓
#     WorkflowExecutor.step()
#     ↓
#     SystemLogic.response()
#     ↓
#     SessionStateManager.save(refresh_ttl=True)

# 🏢 Enterprise Compliance Notes:
#     ✔ GDPR / minimal retention
#     ✔ No long-term storage
#     ✔ Config-driven TTL
#     ✔ Stateless microservice safe
#     ✔ Redis / DynamoDB / MemoryCache compatible

# 📌 Key Design Principle

# Conversation state is temporary context, not memory.
#   If it becomes unreliable — evict it fast.