from ai.intent_detector import detect_intent
from services.slots import extract_slots_from_text

def detect_and_prepare_intent(user_input, session_state, language):
    intent, confidence, slots = detect_intent(user_input)

    session_state.last_intent = intent
    session_state.intent_slots = {s["name"]: s for s in slots} if slots else {}
    session_state.collected_slots = {}

    if slots:
        detected = extract_slots_from_text(
            user_input,
            list(session_state.intent_slots.keys()),
            language=language
        )

        session_state.collected_slots.update({k: v for k, v in detected.items() if v})
        session_state.pending_slots = [
            s for s in session_state.intent_slots
            if s not in session_state.collected_slots
        ]

    return intent, confidence, slots
