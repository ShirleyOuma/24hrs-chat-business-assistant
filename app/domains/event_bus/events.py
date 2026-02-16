# from enum import Enum
# from typing import Optional, Any
# from sqlalchemy.ext.asyncio import AsyncSession

# # -------------------------
# # AI Logic
# # -------------------------
# from app.ai.intents.prompt_builder import build_prompt
# from app.ai.llm.llm_client import run_llm_main
# from app.ai.intents.intents_slots import extract_slots, validate_slots
# from app.ai.memory.ai_memory import SESSION_MEMORY

# # -------------------------
# # Domains
# # -------------------------
# from app.domains.analytics.services import AnalyticsManager
# from app.domains.accounts.repository import AccountsRepository
# from app.domains.event_bus.schemas import SessionState, ChatMessage

# # -------------------------
# # Constants/Settings
# # -------------------------
# from app.core.settings import settings

# # -------------------------------------------------------------------
# # EVENT TYPE
# # -------------------------------------------------------------------
# class EventType(str, Enum):
#     """
#     High-level event categories.

#     EventRouter classifies user input into one of these
#     BEFORE intent detection.
#     """
#     SYSTEM = "system"
#     WORKFLOW = "workflow"
#     BUSINESS = "business"
#     CONTROL = "control"
#     ESCALATION = "escalation"
#     FALLBACK = "fallback"

# # -------------------------------------------------------------------
# # EVENT ROUTER
# # -------------------------------------------------------------------
# # Features:
# #     ✔ Deterministic & Fast

# #     ✔ Only string matching rules → O(1) execution time.
# #     ✔ Prioritized Routing
# #     ✔ Confirmation → Escalation → Workflow → Control → System → Business → Fallback
# #     ✔ Session-Aware
# #     ✔ Uses SessionState.awaiting_confirmation and workflow_step
# #     ✔ Auditable
# #     ✔ _commit() updates SessionState and tracks analytics
# #     ✔ Enterprise-Ready

# #     ✔ Async safe, stateless, compatible with future ML/LLM layers

# # These are orthogonal to intents.

# # SYSTEM       → confirmations, greetings, language, help
# # WORKFLOW     → step-based flows, forms, wizards
# # BUSINESS     → domain-specific logic (support, sales, info)
# # CONTROL      → cancel, repeat, skip, restart
# # ESCALATION   → human handoff
# # FALLBACK     → unknown / unsafe input

# # How it fits your architecture
# #     User Input
# #       ↓
# #     SessionState Manager
# #       ↓
# #     EventRouter.route()   ← THIS
# #       ↓
# #     SystemIntentsLogic | BusinessIntentsLogic | WorkflowIntentsLogic
# #       ↓
# #     detect_and_prepare_intent (smaller, safer)
# #       ↓
# #     Slot / Tone / Policy / RAG / LLM / Response

# from typing import Optional
# from app.core.session_state_manager.session import SessionState
# from app.domains.bot_engine.rules_registry import RoutingRuleRegistry


# class EventRouter:
#     """
#     Production-ready deterministic router.
#     """

#     def __init__(
#         self,
#         session: SessionState,
#         rule_registry: Optional[RoutingRuleRegistry],
#     ):
#         self.session_state = session
#         self.rule_registry = rule_registry

#     async def route(self, user_input: str) -> EventType:
#         text = user_input.strip().lower()

#         for rule in self.rule_registry.get_rules():
#             print(f"[EVENT] {rule}")
#             if rule.matches(text, self.session_state):
#                 return rule.event_type()

#         return EventType.FALLBACK
