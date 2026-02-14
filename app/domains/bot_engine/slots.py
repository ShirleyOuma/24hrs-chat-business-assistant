import re
import json
from typing import Optional, Any, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

from app.domains.sessions.redis import RedisServices
from app.domains.analytics.services import AnalyticsManager
from app.domains.chat.schemas import SessionState
from app.domains.bot_engine.handoff import HandoffLogic

TIME_GREETINGS = {
    "morning": "Good morning",
    "afternoon": "Good afternoon",
    "evening": "Good evening",
    "night": "Good evening",
    }

class SlotObj:
    def __init__(
        self,
        name: str,
        type: str,
        required: bool,
        questions: Optional[List[str]] = None,
        values: Optional[List[str]] = None
    ):
        self.name = name
        self.type = type
        self.required = required
        self.questions = questions or []
        self.values = values or []

class SlotsLogic:
    def __init__(self, db: AsyncSession, analytics: Optional[Any] = None):
        self.db = db
        self.analytics = analytics
        self.slots_logic_greetings = SlotsLogicGreetings(db=db, analytics=analytics)
       
    def process_greetings_response(self, user_text, slots, language: str = "en") -> str:
        print(f"[Slots] {slots}")

        # 1️⃣ Rank slots based on user text
        ranked_slots = self.slots_logic_greetings.handles_greeting(user_text, slots)

        # 2️⃣ Extract slot values (dict) from user input
        slot_values = self.slots_logic_greetings.extract_greeting_slot_values(user_text, ranked_slots)

        # 3️⃣ Build response WITH LANGUAGE
        response = self.slots_logic_greetings.build_response(slot_values, language)

        return response
    
    def extract_slots_from_text(self, user_text: str, expected_slots: list[str], language: str = "en") -> dict:
        """
        Uses LLM to extract slot values from user input text.
        Returns a dict of {slot_name: value} for any detected slots.
        """
        slots_list = "\n".join(f"- {slot}" for slot in expected_slots)
    
        try:
            slots = json.loads(slots_list)
            return slots
        except Exception:
            return {}

    async def handle_slot_continuation(
            self,
            user_input,
            session_state,
            websocket,
            client_id,
        ) -> bool:
            redis = RedisServices(db=self.db)
            session_state.collected_slots[session_state.current_slot] = user_input

            if session_state.pending_slots:
                next_slot = session_state.pending_slots.pop(0)
                session_state.current_slot = next_slot
                await websocket.send_text(
                    session_state.intent_slots[next_slot]["question"]
                )
                redis.save_session(client_id, session_state.to_dict())
                return True

            return False

class SlotsLogicGreetings:

    def __init__(
        self,
        db: AsyncSession,
        analytics: AnalyticsManager = AnalyticsManager,
    ):
        self.db = db
        self.analytics = analytics
        self.TIME_GREETINGS = TIME_GREETINGS

    # -------------------------------------------------
    # Slot scoring (definitions)
    # -------------------------------------------------
    def _score_greetings_slot(self, user_text: str, slot: dict) -> int:
        text = user_text.lower()
        score = 0

        name = slot.get("name", "").lower()
        slot_type = slot.get("type")
        values = slot.get("values", [])

        if name == "default":
            return -100

        if name.replace("_", " ") in text:
            score += 5

        if slot_type == "enum":
            for v in values:
                if v.lower() in text:
                    score += 10

        if name == "time_of_day" and re.search(
            r"\b(morning|afternoon|evening|night)\b", text
        ):
            score += 12

        if name == "user_name" and re.search(
            r"\b(my name is|i am|i'm)\b", text
        ):
            score += 8

        if name == "language" and re.search(
            r"\b(english|swahili|french|arabic|spanish)\b", text
        ):
            score += 8

        if name == "politeness" and re.search(
            r"\b(sir|madam|please)\b", text
        ):
            score += 6

        return score

    def handles_greeting(self, user_text: str, slots: list[dict]) -> list[dict]:
        scored = [
            (self._score_greetings_slot(user_text, slot), slot)
            for slot in slots
        ]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [slot for _, slot in scored]

    # -------------------------------------------------
    # Slot VALUE extraction (THIS WAS MISSING)
    # -------------------------------------------------
    def extract_greeting_slot_values(
        self, user_text: str, slots: list[dict]
    ) -> dict:
        text = user_text.lower()
        values = {}

        for slot in slots:
            name = slot["name"]

            if name == "time_of_day":
                for v in slot.get("values", []):
                    if v in text:
                        values["time_of_day"] = v
                        break

            elif name == "user_name":
                match = re.search(
                    r"(my name is|i am|i'm)\s+(\w+)", text
                )
                if match:
                    values["user_name"] = match.group(2).capitalize()

            elif name == "politeness":
                values["politeness"] = (
                    "formal"
                    if re.search(r"\b(please|sir|madam)\b", text)
                    else "casual"
                )

            elif name == "language":
                for lang in ["english", "swahili", "french", "arabic"]:
                    if lang in text:
                        values["language"] = lang
                        break

        return values

    # -------------------------------------------------
    # Response builder (pure & deterministic)
    # -------------------------------------------------
    def build_response(self, slot_values: dict, language: str = "en") -> str:
        """Build greeting response in the detected language - SIMPLIFIED"""
        from sample_data.language import get_translation
        
        user_name = slot_values.get("user_name")

        # Simple, time-agnostic greetings
        greetings = {
            "en": "Hello",
            "sw": "Habari",
            "fr": "Bonjour",
            "ar": "مرحبا",
            "es": "Hola"
        }
        
        greeting = greetings.get(language, "Hello")

        # Add user name if provided
        if user_name:
            greeting = f"{greeting}, {user_name}"
        
        # Add welcome message
        welcome_messages = {
            "en": "! Thank you for reaching out! I'm here to help you with any enquiry or connect you to our team. How can I assist you today?",
            "sw": "! Asante kwa kuwasiliana! Niko hapa kukusaidia na hoja yoyote. Ninaweza kukusaidia vipi leo?",
            "fr": "! Merci de nous avoir contacté! Je suis là pour vous aider. Comment puis-je vous aider?",
            "ar": "! شكرا للتواصل معنا! أنا هنا لمساعدتك. كيف يمكنني مساعدتك؟",
            "es": "! ¡Gracias por contactarnos! Estoy aquí para ayudarte. ¿Cómo puedo asistirte?"
        }
        
        welcome = welcome_messages.get(language, welcome_messages["en"])
        
        return greeting + welcome

class slots_logic_handoff:

    def __init__(
        self,
        db: AsyncSession,
        analytics: AnalyticsManager = AnalyticsManager,
    ):
        self.db = db
        self.analytics = analytics

    # -------------------------------------------------
    # Slot scoring (definitions)
    # -------------------------------------------------
    def extract_handoff_slot_values(self, user_text: str, slots: List[dict]) -> Dict[str, str]:
        text = user_text.lower()
        values: Dict[str, str] = {}

        for slot in slots:
            name = slot.get("name")

            # 🔴 Urgency
            if name == "urgency":
                if re.search(r"\b(urgent|asap|immediately|emergency)\b", text):
                    values["urgency"] = "high"
                elif re.search(r"\b(soon|quick|fast)\b", text):
                    values["urgency"] = "medium"
                else:
                    values.setdefault("urgency", "low")

            # 🧠 Topic (very lightweight)
            elif name == "topic":
                match = re.search(
                    r"(about|regarding|with|for)\s+(.*)",
                    text
                )
                if match:
                    values["topic"] = match.group(2).strip()

            # 👤 Name
            elif name == "user_name":
                match = re.search(r"(my name is|i am|i'm)\s+(\w+)", text)
                if match:
                    values["user_name"] = match.group(2).capitalize()

        return values

    # -------------------------------------------------
    # Handoff Handler
    # -------------------------------------------------
    async def handle_human_handoff(
        self,
        user_text: str,
        slots: list[dict],
        handoff_logic,  # Instance of HandoffLogic
        session_state: SessionState,
        websocket,  # Add websocket parameter
    ) -> str:
        """Handle immediate escalation to human agent."""
    
        # 1️⃣ Extract any useful info
        slot_values = self.extract_handoff_slot_values(user_text, slots)

        # 2️⃣ Store context for the human agent
        session_state.handoff_context = {
            "message": user_text,
            "slots": slot_values,
            "intent": "human_handoff"
        }

        # 3️⃣ IMMEDIATE escalation
        await handoff_logic.agent_human_handoff(
            session_state=session_state,
            client_id=session_state.client_id,
            websocket_manager=websocket,
            confidence=1.0  # Full confidence - user explicitly asked
        )

        # 4️⃣ User confirmation message
        return "🙋 I'm connecting you to a human agent now. Please hold on."

class slots_confirmation_logic:
    def __init__(
            self,
            db: AsyncSession,
            analytics: AnalyticsManager = AnalyticsManager,
        ):
        self.db = db
        self.analytics = analytics
        self.slots = SlotsLogic(db)

        # safety defaults
        self.confirmation_timeout_seconds = 60

    # ---------------------------------------------------------
    # ENTRY POINT
    # ---------------------------------------------------------
    async def evaluate(
            self,
            session_state: SessionState,
            intent: str,
            intent_config: dict,
            slot_values: dict,
        ) -> Optional[str]:
            """
            Returns:
                - str → response text
                - None → continue normal intent flow
            """

            # 1️⃣ Handle confirmation replies (yes / no / other)
            if intent == "confirmation_response":
                return self._handle_confirmation_response(session_state, slot_values)

            # 2️⃣ Intent requires confirmation
            if intent_config.get("requires_confirmation"):
                return self._ask_confirmation(session_state, intent_config)

            return None  # no confirmation needed

    # ---------------------------------------------------------
    # ASK CONFIRMATION
    # ---------------------------------------------------------
    def _ask_confirmation(self, session_state, intent_config: dict) -> str:
        confirmation = intent_config["confirmation"]

        session_state.awaiting_confirmation = {
            "intent": intent_config["tag"],
            "action": confirmation["action"],
            "asked_at": datetime.utcnow(),
        }

        self.analytics.track_event(
            "confirmation_requested",
            {"intent": intent_config["tag"]}
        )

        return confirmation["question"]

    # ---------------------------------------------------------
    # HANDLE YES / NO
    # ---------------------------------------------------------
    def _handle_confirmation_response(
            self,
            session_state,
            slot_values: dict,
        ) -> str:
            pending = session_state.awaiting_confirmation

            if not pending:
                return "I’m not sure what you’re confirming."

            # Expired?
            if self._is_expired(pending):
                session_state.awaiting_confirmation = None
                return "That request expired. Please try again."

            confirmation = slot_values.get("confirmation")
            action = pending["action"]

            # Clear state first (VERY IMPORTANT)
            session_state.awaiting_confirmation = None

            if confirmation == "yes":
                self.analytics.track_event(
                    "confirmation_accepted",
                    {"action": action}
                )
                return self._execute_action(action, session_state)

            if confirmation == "no":
                self.analytics.track_event(
                    "confirmation_rejected",
                    {"action": action}
                )
                return "Alright, cancelled ✅"

            return "Please answer with yes or no."

    # ---------------------------------------------------------
    # EXECUTE CONFIRMED ACTION
    # ---------------------------------------------------------
    def _execute_action(self, action: str, session_state) -> str:
        if action == "human_handoff":
            return HandoffLogic.agent_human_handoff()

        if action == "delete_account":
            return "Your account has been deleted."

        return "Done."

    # ---------------------------------------------------------
    # UTILITIES
    # ---------------------------------------------------------
    def _is_expired(self, pending: dict) -> bool:
        return (
                datetime.utcnow() - pending["asked_at"]
                > timedelta(seconds=self.confirmation_timeout_seconds)
            )


