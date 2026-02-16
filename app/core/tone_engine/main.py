from enum import Enum
from typing import Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.event_bus.session import SessionState

# -------------------------
# CORE
# -------------------------
from app.db.sessions import get_db

# -------------------------
# DOMAIN
# -------------------------
from app.domains.analytics.services import AnalyticsManager

class Tone(str, Enum):
    """
    Supported conversational tones.

    These should be intentionally limited to ensure
    deterministic, brand-safe responses.
    """
    FORMAL = "formal"
    CASUAL = "casual"
    EMPATHETIC = "empathetic"
    NEUTRAL = "neutral"
    PROFESSIONAL = "professional"


class ToneSource(str, Enum):
    """
    Indicates how the tone was selected.
    Used for analytics, auditing, and compliance.
    """
    POLICY = "policy"
    EXPLICIT = "explicit"
    INFERRED = "inferred"
    OVERRIDE = "override"
    DEFAULT = "default"



class ToneEngine:
    """
    ToneEngine is responsible for resolving, enforcing,
    and (when allowed) overriding the conversational tone
    for an entire session.

    CORE PRINCIPLES
    ----------------
    1. Tone is resolved ONCE per session
    2. Tone is deterministic (no randomness)
    3. Business policy always overrides user preference
    4. Only specific intents may override tone (complaints, dissatisfaction)
    5. All downstream systems CONSUME tone, never decide it
    """
    def __init__(self, db: AsyncSession, analytics: Optional[AnalyticsManager] = None):
        self.analytics = analytics
    # ---------------------------------------------------------
    # DEFAULT TONE POLICIES (can be moved to DB or config)
    # ---------------------------------------------------------
    BUSINESS_TONE_POLICY: Dict[str, Dict[str, object]] = {
        "government": {
            "default": Tone.FORMAL,
            "allowed": [Tone.FORMAL],
        },
        "ngo": {
            "default": Tone.EMPATHETIC,
            "allowed": [Tone.FORMAL, Tone.EMPATHETIC],
        },
        "enterprise": {
            "default": Tone.PROFESSIONAL,
            "allowed": [Tone.FORMAL, Tone.PROFESSIONAL],
        },
        "retail": {
            "default": Tone.CASUAL,
            "allowed": [Tone.CASUAL, Tone.PROFESSIONAL],
        },
        "default": {
            "default": Tone.NEUTRAL,
            "allowed": [
                Tone.NEUTRAL,
                Tone.PROFESSIONAL,
                Tone.CASUAL,
            ],
        },
    }

    # ---------------------------------------------------------
    # RESOLVE TONE LOCK
    # ---------------------------------------------------------

    def resolve_and_lock(
        self,
        session_state: SessionState,
        intent: str,
        business_type: str = "default",
        explicit_tone: Optional[str] = None,    
        slots: Optional[dict] = None,
    ) -> None:
        """
        Resolve and lock the tone for the session.

        This should be called:
        - After language_selection
        - Before any business / AI responses

        Once locked, tone cannot change unless explicitly overridden.
        """

        try:
            
            # Safety: ensure attribute exists
            if not hasattr(session_state, "tone_locked"):
                session_state.tone_locked = False

            # Do nothing if tone already locked
            if session_state.tone_locked == True:
                return

            # 1. Apply business policy FIRST
            policy_tone = self._apply_business_policy(
                session_state=session_state,
                business_type=business_type,
            )

            # 2. Explicit user tone request (if allowed by policy)
            if explicit_tone:
                explicit = self._validate_explicit_tone(
                    explicit_tone,
                    session_state.allowed_tones,
                )
                if explicit:
                    self._lock_tone(
                        session_state,
                        explicit,
                        ToneSource.EXPLICIT,
                    )
                    return

            # 3. Infer tone from intent / context
            inferred = self._infer_tone_from_intent(intent)
            if inferred and inferred in session_state.allowed_tones:
                self._lock_tone(
                    session_state,
                    inferred,
                    ToneSource.INFERRED,
                )
                return

            # 4. Fallback to policy default
            self._lock_tone(
                session_state,
                policy_tone,
                ToneSource.POLICY,
            )
        
        except Exception as e:
            raise e

    # ---------------------------------------------------------
    # OVERRIDES (VERY RESTRICTED)
    # ---------------------------------------------------------

    def override_tone(
        self,
        session_state,
        new_tone: Tone,
        reason: str,
    ) -> bool:
        """
        Override the current tone.

        This is ONLY allowed for:
        - Complaints
        - Dissatisfaction flows
        - Emotional escalation

        Returns True if override succeeded.
        """
        try:
            if new_tone not in session_state.allowed_tones:
                return False

            session_state.tone = new_tone
            session_state.tone_source = ToneSource.OVERRIDE
            session_state.tone_locked = True

            # Optional analytics hook
            session_state.log_event(
                "tone_overridden",
                {
                    "new_tone": new_tone,
                    "reason": reason,
                },
            )

            return True
        
        except Exception as e:
            raise e

    # ---------------------------------------------------------
    # INTERNAL HELPERS
    # ---------------------------------------------------------

    def _apply_business_policy(self, session_state, business_type: str) -> Tone:
        """
        Apply business-level tone policy.
        This ALWAYS runs first.
        """
        try:
            policy = self.BUSINESS_TONE_POLICY.get(
                business_type,
                self.BUSINESS_TONE_POLICY["default"],
            )

            session_state.allowed_tones = policy["allowed"]

            return policy["default"]
        
        except Exception as e:
            raise e

    def _validate_explicit_tone(
        self,
        explicit_tone: str,
        allowed_tones: list,
    ) -> Optional[Tone]:
        """
        Validate user-requested tone against policy.
        """
        try:
            tone = Tone(explicit_tone)
            return tone if tone in allowed_tones else None
        except ValueError:
            return None

    def _infer_tone_from_intent(self, intent: str) -> Optional[Tone]:
        """
        Infer tone based on intent category.

        This is intentionally conservative.
        """
        try:

            if intent in (
                "complaint",
                "technical_support",
                "refund_request",
                "satisfaction_check",
            ):
                return Tone.EMPATHETIC

            if intent in (
                "company_profile",
                "certifications",
                "partners",
            ):
                return Tone.FORMAL

            if intent in (
                "products",
                "events",
                "promotions",
            ):
                return Tone.CASUAL

            return None
        
        except Exception as e:
            raise e

    def _lock_tone(
        self,
        session_state: SessionState,
        tone: Tone,
        source: ToneSource,
    ) -> None:
        """
        Lock the tone into the session state.
        """
        try:
            session_state.tone = tone
            session_state.tone_source = source
            session_state.tone_locked = True

            session_state.log_event(
                    "tone_locked",
                    {
                        "tone": tone,
                        "source": source,
                    },
                )


        except Exception as e:
            raise e
