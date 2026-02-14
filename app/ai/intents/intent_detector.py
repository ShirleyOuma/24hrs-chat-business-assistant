import os
import json
import numpy as np
from typing import Tuple, Dict
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

from app.core.settings import settings
from app.domains.bot_engine.knowledge.intents.main import get_intents

# -----------------------
# Local SentenceTransformer model
# -----------------------
# You can use any small, free model like 'all-MiniLM-L6-v2'
model_name = "all-MiniLM-L6-v2"
embed_model = SentenceTransformer(model_name)

# -----------------------
# Load intents
# -----------------------
INTENTS_RAW = get_intents()

# -----------------------
# Precompute intent embeddings
# -----------------------
INTENT_VECTORS = []

print("[INTENT] Computing embeddings for the first time...")
for intent in INTENTS_RAW:
    patterns = intent.get("patterns", [])
    if not patterns:
        continue
    # Store ALL pattern vectors individually (much better matching)
    pattern_vectors = [np.array(embed_model.encode(p)) for p in patterns]
    INTENT_VECTORS.append({
        "tag": intent["tag"],
        "vectors": pattern_vectors,   # ← store ALL vectors, not average
        "slots": intent.get("slots", {}),
    })

# -----------------------
# Intent confidence thresholds
# -----------------------
# -----------------------
# Intent confidence thresholds - INCREASED for better accuracy
# -----------------------
INTENT_CONFIDENCE = {
    "greeting": 0.20,
    "goodbye": 0.20,
    "confirmation_response": 0.15,
    "business_overview": 0.30,
    "company_overview": 0.30,
    "pricing_inquiry": 0.30,
    "booking_inquiry": 0.28,
    "faq": 0.28,
    "business_hours": 0.28,
    "holiday_hours": 0.28,
    "after_hours": 0.28,
    "location": 0.28,
    "contact_information": 0.28,
    "payment_methods": 0.28,
    "cancellation_policy": 0.28,
    "refund_policy": 0.28,
    "services_inquiry": 0.28,
    "product_inquiry": 0.28,
    "human_handoff": 0.28,
    "satisfaction_check": 0.25,
    "repeat_previous": 0.25,
    "skip_step": 0.25,
    "help": 0.25,
    "complaint": 0.28,
    "technical_support": 0.28,
    "bot_identity": 0.28,
    "bot_capabilities": 0.28,
    "why_choose_us": 0.28,
    "certifications": 0.28,
    "leadership_team": 0.28,
    "discounts": 0.28,
    "pricing_inquiry": 0.28,
    "frustrated_user": 0.25,
    "urgent_request": 0.25,
}

DEFAULT_THRESHOLD = 0.25

 

# -----------------------
# Intent detection
# -----------------------
def detect_intent(user_text: str) -> Tuple[str, float, list]:
    """
    Returns:
        intent_tag (str)
        confidence (float)
        slots (list) - ALWAYS a list
    """
    user_vector = np.array(embed_model.encode(user_text)).reshape(1, -1)

    best_intent = "out_of_scope"
    best_score = 0.0
    best_slots = []

    for item in INTENT_VECTORS:
        # Compare against ALL pattern vectors, take the best match
        scores = [
            cosine_similarity(user_vector, v.reshape(1, -1))[0][0]
            for v in item["vectors"]
        ]
        score = max(scores)   # ← best match wins, not average
        if score > best_score:
            best_score = score
            best_intent = item["tag"]
            best_slots = item.get("slots", [])

    threshold = INTENT_CONFIDENCE.get(best_intent, DEFAULT_THRESHOLD)
    if best_score < threshold:
        return "out_of_scope", 0.0, []

    # CRITICAL FIX: Ensure slots is ALWAYS a list
    if isinstance(best_slots, dict):
        # Convert dict to empty list - intent handlers will manage their own slot logic
        best_slots = []
    elif not isinstance(best_slots, list):
        best_slots = []
    
    return best_intent, float(best_score), best_slots
