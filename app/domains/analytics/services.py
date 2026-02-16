

from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

class AnalyticsManager:
    """
    Centralized analytics tracker for intents, slots, tone, confirmation, handoff.
    """
    def __init__(self, db: Optional[AsyncSession]):
        self.db = db
        self.repo = None
    async def track(
        self,
        session_state,
        intent: str,
        confidence: float,
        tone: Optional[str] = None,
    ):
        if not self.analytics:
            return

        self.analytics.track_event(
            "chatbot_interaction",
            {
                "intent": intent,
                "confidence": confidence,
                "slots": getattr(session_state, "intent_slots", {}),
                "collected_slots": getattr(session_state, "collected_slots", {}),
                "pending_slots": getattr(session_state, "pending_slots", []),
                "tone": tone,
                "confirmed": getattr(session_state, "confirmed", None),
                "needs_followup": getattr(session_state, "needs_followup", None),
                "handoff_required": getattr(session_state, "handoff_required", None),
            }
        )
