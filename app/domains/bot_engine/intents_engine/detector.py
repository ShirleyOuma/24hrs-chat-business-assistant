from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, Dict, List, Optional, Tuple

from app.core.session_state_manager.session import SessionState
from app.core.tone_engine.main import ToneEngine

from app.domains.analytics.services import AnalyticsManager
from app.domains.bot_engine.slots import SlotFlowEngine


# Predefined system intent metadata (can be extended for domain intents)
SYSTEM_INTENTS: Dict[str, Dict[str, Any]] = {
        "greeting": {
            "purpose": "Welcome user",
            "tone_control": "Resolved by ToneEngine",
            "slots": [
                {"name": "user_name", "type": "string", "required": False},
                {"name": "time_of_day", "type": "enum", "values": ["morning", "afternoon", "evening", "night"], "required": False},
            ],
            "conditional_steps": "Optional handoff prompt",
            "enterprise_notes": "Entry point for tone locking",
        },
        "salutation": {
            "purpose": "Casual greeting",
            "tone_control": "Uses session tone",
            "slots": [],
            "conditional_steps": None,
            "enterprise_notes": "Lightweight variant of greeting",
        },
        "goodbye": {
            "purpose": "End conversation",
            "tone_control": "Inherits tone",
            "slots": [],
            "conditional_steps": None,
            "enterprise_notes": "Brand-safe closing",
        },
        "fallback": {
            "purpose": "Unknown input",
            "tone_control": "Neutral",
            "slots": [],
            "conditional_steps": "Retry → handoff",
            "enterprise_notes": "Safe default",
        },
        # Add other intents as needed
    }
        

class IntentMetadata:
    """
    Represents the full metadata for an intent in the enterprise chatbot.

    Attributes:
        tag (str): Unique intent tag (e.g., "greeting", "fallback").
        purpose (str): Description of the intent's purpose.
        tone_control (str): Tone enforcement policy (Resolved by ToneEngine, Inherits tone, Neutral, etc.).
        slots (List[Dict[str, Any]]): List of slots expected for this intent.
        conditional_steps (Optional[str]): Conditional or multi-step behavior description.
        enterprise_notes (Optional[str]): Additional enterprise notes or comments.
        confidence (float): Confidence score of the detected intent (0-1).
    """
    def __init__(
        self,
        tag: str,
        purpose: str,
        tone_control: str,
        slots: List[Dict[str, Any]],
        conditional_steps: Optional[str] = None,
        enterprise_notes: Optional[str] = None,
        confidence: float = 0.0,
    ):
        self.tag = tag
        self.purpose = purpose
        self.tone_control = tone_control
        self.slots = slots
        self.conditional_steps = conditional_steps
        self.enterprise_notes = enterprise_notes
        self.confidence = confidence

    def to_dict(self) -> Dict[str, Any]:
        """Return a dictionary representation of the intent metadata."""
        return {
            "tag": self.tag,
            "purpose": self.purpose,
            "tone_control": self.tone_control,
            "slots": self.slots,
            "conditional_steps": self.conditional_steps,
            "enterprise_notes": self.enterprise_notes,
            "confidence": self.confidence,
        }


class IntentDetector:
    """
    Enterprise Intent Detector / Router

    Responsibilities:
    -----------------
    1. Detect intent from user input using NLU / rules / regex
    2. Assign confidence scores
    3. Extract preliminary slot candidates
    4. Enforce intent priority (confirmation > handoff > greeting > domain > fallback)
    5. Initialize slot flows in SessionState
    6. Integrate with ToneEngine
    7. Track analytics events

    All downstream systems consume session_state to operate deterministically.
    """

    def __init__(
        self,
        db: AsyncSession,
        tone_engine: Optional[ToneEngine] = None,
        analytics: Optional[AnalyticsManager] = None,
        slots_flow_engine: Optional[SlotFlowEngine] = None,
    ):
        self.db = db
        self.analytics = analytics
        self.tone_engine = tone_engine
        self.slot_engine = slots_flow_engine
        self.SYSTEM_INTENTS = SYSTEM_INTENTS 

        # Intent priority ensures critical intents are always handled first
        self.intent_priority = [
            "confirmation_response",
            "human_handoff",
            "greeting",
            "salutation",
            "business_info",
            "support",
            "data_collection",
            "fallback",
        ]

    # -------------------------------------------------
    # Public: Detect Intent + Return IntentMetadata
    # -------------------------------------------------
    def detect_and_prepare_intent(
        self, user_input: str, session_state: SessionState, language: str
    ) -> IntentMetadata:
        """
        Detect the user's intent, enforce priority, extract slots, resolve tone, and
        return a structured IntentMetadata object.

        Args:
            user_input (str): Text input from the user.
            session_state (SessionState): The current conversation/session state.
            language (str): User's preferred language for slot extraction.

        Returns:
            IntentMetadata: Fully populated intent object with slots, tone, and notes.
        """
        try:
            # 1️⃣ Detect intent using simple NLU / rules
            intent_tag, confidence, slots = self._detect_intent(user_input)

            # 2️⃣ Apply intent priority
            intent_tag = self._apply_priority(intent_tag, session_state)

            # 3️⃣ Update session_state
            session_state.last_intent = intent_tag
            session_state.last_intent_at = datetime.utcnow()
            session_state.intent_slots = {s["name"]: s for s in slots} if slots else {}
            session_state.collected_slots = {}

            # 4️⃣ Extract slot values from user input
            if slots:
                detected = self.slot_engine.extract_values_from_text(
                    user_input,
                    list(session_state.intent_slots.keys()),
                    language=language,
                )
                session_state.collected_slots.update({k: v for k, v in detected.items() if v})
                session_state.pending_slots = [
                    s for s in session_state.intent_slots if s not in session_state.collected_slots
                ]

            # 5️⃣ Resolve tone
            self.tone_engine.resolve_and_lock(
                session_state=session_state,
                intent=intent_tag,
                business_type=session_state.policy_flags.get("business_type", "default"),
                explicit_tone=session_state.collected_slots.get("politeness"),
            )

            # 6️⃣ Fetch full intent metadata
            metadata = self.SYSTEM_INTENTS.get(intent_tag, {})
            intent_metadata = IntentMetadata(
                tag=intent_tag,
                purpose=metadata.get("purpose", ""),
                tone_control=metadata.get("tone_control", ""),
                slots=slots,
                conditional_steps=metadata.get("conditional_steps"),
                enterprise_notes=metadata.get("enterprise_notes"),
                confidence=confidence,
            )

            # 7️⃣ Track analytics
            # if self.analytics:
            #     self.analytics.track_event(
            #         "intent_detected",
            #         {
            #             "intent": intent_metadata.tag,
            #             "confidence": intent_metadata.confidence,
            #             "slots": session_state.intent_slots,
            #             "collected": session_state.collected_slots,
            #         }
            #     )


            print(f"[META DATA] {intent_metadata.__dict__}")

            return intent_metadata

        except Exception as e:
            raise e

    # --------------------------
    # Internal: Simple NLU / Rules
    # --------------------------
    def _detect_intent(self, text: str) -> Tuple[str, float, List[Dict[str, Any]]]:
        """
        Simulated NLU detection using simple rules. Replace with ML/LLM model for production.

        Returns:
            intent_tag (str): Detected intent
            confidence (float): Confidence score 0-1
            slots (List[dict]): Preliminary slot definitions
        """
        try:
            text_lower = text.lower()
            slots: List[Dict[str, Any]] = []

            if any(word in text_lower for word in ["hi", "hello", "hey"]):
                intent_tag = "greeting"
                confidence = 0.99
                slots = self.SYSTEM_INTENTS["greeting"]["slots"]
            elif any(word in text_lower for word in ["bye", "goodbye"]):
                intent_tag = "goodbye"
                confidence = 0.95
            else:
                intent_tag = "fallback"
                confidence = 0.5

            return intent_tag, confidence, slots
    
        except Exception as e:
            raise RuntimeError(f"Intent detection failed: {e}") from e

    # --------------------------
    # Internal: Enforce Priority
    # --------------------------
    def _apply_priority(self, intent: str, session_state: SessionState) -> str:
        """
        Override intent if a high-priority intent exists in the priority list.
        """
        for high_priority in self.intent_priority:
            if intent == high_priority:
                return intent
        return intent
        
    def _detect_intent(self, text: str) -> Tuple[str, float, List[Dict[str, Any]]]:
        """
        Simulated NLU detection using simple rules. Replace with ML/LLM model for production.

        Returns:
            intent_tag (str): Detected intent
            confidence (float): Confidence score 0-1
            slots (List[dict]): Preliminary slot definitions
        """
        try:
            
            text_lower = text.lower()
            slots: List[Dict[str, Any]] = []

            if any(word in text_lower for word in ["hi", "hello", "hey"]):
                intent_tag = "greeting"
                confidence = 0.99
                slots = self.SYSTEM_INTENTS["greeting"]["slots"]
            elif any(word in text_lower for word in ["bye", "goodbye"]):
                intent_tag = "goodbye"
                confidence = 0.95
            else:
                intent_tag = "fallback"
                confidence = 0.5

            return intent_tag, confidence, slots
    
        except Exception as e:
            raise RuntimeError(f"Intent detection failed: {e}") from e
