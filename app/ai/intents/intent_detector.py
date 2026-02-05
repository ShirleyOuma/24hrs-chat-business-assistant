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

    # Combine patterns → single semantic vector
    combined_text = " ".join(patterns)
    vector = embed_model.encode(combined_text)  # local embedding

    INTENT_VECTORS.append({
        "tag": intent["tag"],
        "vector": np.array(vector),
        "slots": intent.get("slots", {}),
    })

# -----------------------
# Intent confidence thresholds
# -----------------------
INTENT_CONFIDENCE = {
    "greeting": 0.30,
    "business_overview": 0.40,
    "pricing": 0.50,
    "booking": 0.45,
    "faq": 0.35,
}

DEFAULT_THRESHOLD = 0.35

# -----------------------
# Intent detection
# -----------------------
def detect_intent(user_text: str) -> Tuple[str, float, Dict]:
    """
    Returns:
        intent_tag (str)
        confidence (float)
        slots (dict)
    """
    user_vector = np.array(embed_model.encode(user_text)).reshape(1, -1)

    best_intent = "out_of_scope"
    best_score = 0.0
    best_slots = {}

    for item in INTENT_VECTORS:
        intent_vector = item["vector"].reshape(1, -1)
        score = cosine_similarity(user_vector, intent_vector)[0][0]

        if score > best_score:
            best_score = score
            best_intent = item["tag"]
            best_slots = item.get("slots", {})

    threshold = INTENT_CONFIDENCE.get(best_intent, DEFAULT_THRESHOLD)
    if best_score < threshold:
        return "out_of_scope", 0.0, {}

    return best_intent, float(best_score), best_slots
