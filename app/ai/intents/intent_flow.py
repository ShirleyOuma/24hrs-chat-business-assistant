import time
from ai.prompt_builder import validate_slot_value
from ai.llm_client import run_llm_main
from ai.intent_definitions import INTENT_MAP  # your intents with slots
from typing import Optional

INTENT_TIMEOUT = 180  # seconds


def is_change_request(text: str) -> Optional[str]:
    """
    Detect if user wants to change a previous slot answer.
    Returns the slot name if found.
    """
    text = text.lower()
    for key in ["change", "update", "edit"]:
        if key in text:
            return text.split()[-1]  # last word assumed slot name
    return None


def summarize_intent(intent_tag: str, slots: dict) -> str:
    """
    Auto-summarize collected slot values.
    """
    summary = f"📋 Summary for {intent_tag.replace('_', ' ').title()}:\n"
    for k, v in slots.items():
        summary += f"- {k}: {v}\n"
    return summary


def llm_clarify(slot_name: str, user_text: str) -> str:
    """
    Ask LLM to clarify unclear slot value.
    """
    prompt = f"""
    User response: {user_text}
    We need a clear value for: {slot_name}.
    Ask a short clarification question.
    """
    return run_llm_main(prompt)


def handle_intent_flow(session, user_text: str) -> str:
    """
    Main multi-turn slot handler.
    """
    now = time.time()

    # ⏳ Timeout inactive intent
    if session.active_intent and now - session.last_active > INTENT_TIMEOUT:
        session.active_intent = None
        session.intent_step = 0
        session.slots = {}
        return "⏱ Session expired. Let's start again."

    session.last_active = now

    # No active intent? Start a new one (should be set outside this function)
    if not session.active_intent:
        return None

    intent_def = INTENT_MAP[session.active_intent]
    slots = intent_def.get("slots", [])

    # 🔁 Check for change request
    change_slot = is_change_request(user_text)
    if change_slot and change_slot in session.slots:
        session.intent_step = [
            i for i, s in enumerate(slots) if s["name"] == change_slot
        ][0]
        return f"Okay, what is the new value for {change_slot}?"

    # 💾 Save previous slot answer
    if session.intent_step > 0:
        prev_slot = slots[session.intent_step - 1]
        slot_name = prev_slot["name"]
        validator = prev_slot.get("validator")
        value = user_text.strip()

        # ✅ Validate slot
        if not validate_slot_value(slot_name, value, validator):
            return p
