# utils/augment_intents.py
import json
from itertools import chain

# Load your intents.json
with open("data/intents.json", "r", encoding="utf-8") as f:
    data = json.load(f)

INTENTS = data["intents"]

# Simple paraphrase expansions (can extend or use LLM later)
PARAPHRASES = {
    "what": ["Can you tell me", "I want to know", "Please explain", "Could you describe", "Give me info about"],
    "how": ["How do I", "Explain how to", "Steps to", "Guide me to", "Tell me how to"]
}

def augment_example(text: str) -> list[str]:
    """
        Generate simple paraphrased examples from a base example.
        This is a script you run manually (or in a dev setup) to generate intents_augmented.json.

        Run before starting your bot, or anytime you:

            - Add a new intent

            - Add examples to an existing intent

            - Want to improve semantic matching
        Command line:
            -   python utils/augment_intents.py
    """
    text_lower = text.lower()
    variants = [text]
    
    # Apply simple "what" paraphrases
    if text_lower.startswith("what") or "what" in text_lower:
        variants += [p + text[4:] for p in PARAPHRASES["what"]]
    
    # Apply simple "how" paraphrases
    if text_lower.startswith("how") or "how" in text_lower:
        variants += [p + text[3:] for p in PARAPHRASES["how"]]
    
    return list(set(variants))  # remove duplicates

# Iterate all intents
for intent in INTENTS:
    examples = intent.get("examples", [])
    new_examples = list(chain.from_iterable(augment_example(e) for e in examples))
    # Optionally: truncate, remove duplicates, keep 10-20 examples per intent
    intent["examples"] = list(dict.fromkeys(new_examples))[:20]

# Save back to file
with open("data/intents_augmented.json", "w", encoding="utf-8") as f:
    json.dump({"intents": INTENTS}, f, indent=2, ensure_ascii=False)

print("✅ Intents augmented and saved to intents_augmented.json")
