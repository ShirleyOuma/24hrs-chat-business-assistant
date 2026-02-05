from app.domains.bot_engine.knowledge.intents.main import get_slots

INTENT_SLOTS = get_slots()

# Slot extraction (simple rule-based for now)
def extract_slots(user_text: str) -> dict:
    text = user_text.lower()

    slots = {}

    if "hair" in text:
        slots["service"] = "hair"
    if "nails" in text:
        slots["service"] = "nails"
    if "tomorrow" in text:
        slots["date"] = "tomorrow"

    return slots

# Slot validation method (outside prompt builder ✅)
def validate_slots(intent: str, slots: dict) -> list[str]:
    """
    Returns a list of missing required slots for the intent.
    """
    required = INTENT_SLOTS.get(intent, [])
    return [slot for slot in required if slot not in slots]
