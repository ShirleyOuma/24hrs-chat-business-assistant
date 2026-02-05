# ai/intent_faiss.py
import os
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

from app.domains.bot_engine.knowledge.intents.main import get_intents

INTENTS_JSON_PATH = get_intents()
MODEL_NAME = os.getenv("MODEL_NAME") 

class IntentFAISS:
    """
        FAISS for Intent Detection (O(1) Lookup)
        What it does

            - Stores intent embeddings in FAISS
        How it works:

            - Load all intents → combine patterns into single string
            - Encode each intent with embeddings → sentence-transformers
            - Add embeddings to FAISS → O(1) vector lookup
            - Query → encode user text → FAISS nearest neighbor
            - Confidence → simple formula: 1 / (1 + L2 distance)
    """
    def __init__(self):
        self.model = SentenceTransformer(MODEL_NAME)
        self.intents = []          # list of intent dicts
        self.embeddings = None     # numpy array
        self.index = None          # FAISS index
        self.load_intents()

    def load_intents(self):
        """Load intents and build FAISS index"""
        if not Path(INTENTS_JSON_PATH).exists():
            raise FileNotFoundError(f"{INTENTS_JSON_PATH} not found!")

        with open(INTENTS_JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.intents = data.get("intents", [])

        # Build a single embedding per intent (all patterns combined)
        texts = []
        for intent in self.intents:
            combined_patterns = " ".join(intent.get("patterns", []))
            texts.append(combined_patterns if combined_patterns else intent["tag"])

        self.embeddings = self.model.encode(texts, convert_to_numpy=True).astype("float32")
        dim = self.embeddings.shape[1]

        # Create FAISS index
        self.index = faiss.IndexFlatL2(dim)  # L2 distance
        self.index.add(self.embeddings)
        print(f"[IntentFAISS] Loaded {len(self.intents)} intents into FAISS index.")

    def detect_intent(self, user_text: str):
        """Return best intent and similarity score"""
        query_vec = self.model.encode([user_text], convert_to_numpy=True).astype("float32")
        D, I = self.index.search(query_vec, k=1)  # top-1 intent
        best_idx = int(I[0][0])
        score = float(D[0][0])

        best_intent = self.intents[best_idx]
        return {
            "tag": best_intent["tag"],
            "slots": best_intent.get("slots", {}),
            "confidence": 1 / (1 + score)  # simple L2 -> confidence conversion
        }


# -----------------------
# Example usage
# -----------------------
if __name__ == "__main__":
    faiss_intent = IntentFAISS()
    result = faiss_intent.detect_intent("I want to book a meeting")
    print(result)
