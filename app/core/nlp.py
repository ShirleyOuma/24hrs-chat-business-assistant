import spacy
from spacy.language import Language
from spacy_langdetect import LanguageDetector
from data.greetings_language_map import GREETING_LANG_MAP

# -----------------------------
# Load SpaCy model once at startup
# -----------------------------
nlp = spacy.load("en_core_web_sm")

# Add the language detector to the pipeline
# def get_lang_detector(nlp, name):
#     return LanguageDetector()

# Language.factory("language_detector", func=get_lang_detector)
# nlp.add_pipe("language_detector", last=True)

# -----------------------------
# Preprocessing / Lemmatization
# -----------------------------
def preprocess(sentence: str):
    """
    Tokenize and lemmatize the input sentence using SpaCy.
    Returns a list of lowercase lemmas.
    """
    doc = nlp(sentence)
    return [token.lemma_.lower() for token in doc if not token.is_punct and not token.is_space]

# -----------------------------
# Text Analysis
# -----------------------------
def analyze_text(text: str):
    doc = nlp(text)
    tokens = [token.text for token in doc]
    lemmas = [token.lemma_ for token in doc]
    entities = [(ent.text, ent.label_) for ent in doc.ents]

    return {
        "original": text,
        "tokens": tokens,
        "lemmas": lemmas,
        "entities": entities
    }

# -----------------------------
# Language Detection
# -----------------------------
# def detect_language(text: str) -> str | None:
#     text_lower = text.strip().lower()
    
#     # Fallback for greetings
#     if text_lower in GREETING_LANG_MAP:
#         return GREETING_LANG_MAP[text_lower]

#     # SpaCy detection
#     try:
#         doc = nlp(text)
#         lang_info = doc._.language
#         lang = lang_info.get("language")
#         score = lang_info.get("score", 0)
#         if lang in SUPPORTED_LANGUAGES and score > 0.5:
#             print(f"[detect_language] Language supported !")
#             return lang
#         else:
#             print(f"[detect_language] Language not supported !")
#             return None
#     except Exception as e:
#         print(f"[detect_language error] {e}")
#         return None
