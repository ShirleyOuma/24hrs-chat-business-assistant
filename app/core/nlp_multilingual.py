import spacy
from spacy.language import Language
from spacy_langdetect import LanguageDetector
import importlib.util
from app.domains.bot_engine.knowledge.language.main import languageData
from transformers import pipeline


# Helper to check if a SpaCy model is installed
def is_model_installed(model_name: str) -> bool:
    return importlib.util.find_spec(model_name) is not None

# 1️⃣ Define supported languages and their SpaCy models
SUPPORTED_LANGUAGES = {
    "en": "en_core_web_sm",
    "sw": "xx_ent_wiki_sm",  # multilingual small model for Swahili
    "fr": "fr_core_news_sm"  # optional French
}


# 2️⃣ Add language detector to all loaded models
def get_lang_detector(nlp, name):
    return LanguageDetector()

# 3️⃣ Load only installed models
# LANG_MODELS = {}
# for lang, model_name in SUPPORTED_LANGUAGES.items():
#     if is_model_installed(model_name):
#         LANG_MODELS[lang] = spacy.load(model_name)
#     else:
#         print(f"⚠ Model '{model_name}' for language '{lang}' not installed. Skipping.")

LANG_MODELS = {}
for lang, model_name in SUPPORTED_LANGUAGES.items():
    if is_model_installed(model_name):
        nlp_model = spacy.load(model_name)
        if not nlp_model.has_pipe("language_detector"):
            Language.factory("language_detector", func=get_lang_detector)
            nlp_model.add_pipe("language_detector", last=True)
        LANG_MODELS[lang] = nlp_model
    else:
        print(f"⚠ Model '{model_name}' for '{lang}' not installed. Skipping.")


for model in LANG_MODELS.values():
    if not model.has_pipe("language_detector"):
        Language.factory("language_detector", func=get_lang_detector)
        model.add_pipe("language_detector", last=True)

# 4️⃣ Detect language
def detect_language(text: str) -> str:
    """
    Detect language using the English model (fallback) or first loaded model.
    Returns ISO 639-1 code of detected language.
    Defaults to 'en' if detection fails.
    """
    fallback_model = LANG_MODELS.get("en") or next(iter(LANG_MODELS.values()))
    doc = fallback_model(text)
    lang_code = getattr(doc._, "language", {}).get("language", "en")
    return lang_code if lang_code in LANG_MODELS else "en"

def detect_language_(text: str) -> str | None:
    text_lower = text.strip().lower()
    
    # Fallback for greetings
    if text_lower in GREETING_LANG_MAP:
        return GREETING_LANG_MAP[text_lower]

    # SpaCy detection
    try:
        doc = nlp(text)
        lang_info = doc._.language
        lang = lang_info.get("language")
        score = lang_info.get("score", 0)
        if lang in SUPPORTED_LANGUAGES and score > 0.5:
            print(f"[detect_language] Language supported !")
            return lang
        else:
            print(f"[detect_language] Language not supported !")
            return None
    except Exception as e:
        print(f"[detect_language error] {e}")
        return None

# 5️⃣ Preprocess text (tokenize + lemmatize)
def preprocess(text: str, lang: str | None = None):
    lang = lang or detect_language(text)
    nlp_model = LANG_MODELS.get(lang, LANG_MODELS.get("en"))
    doc = nlp_model(text)
    return [token.lemma_.lower() for token in doc if not token.is_punct and not token.is_space]

# 6️⃣ Full NLP analysis
def analyze_text(text: str, lang: str | None = None):
    lang = lang or detect_language(text)
    nlp_model = LANG_MODELS.get(lang, LANG_MODELS.get("en"))
    doc = nlp_model(text)

    tokens = [token.text for token in doc]
    lemmas = [token.lemma_ for token in doc]
    entities = [(ent.text, ent.label_) for ent in doc.ents]

    return {
        "original": text,
        "language": lang,
        "tokens": tokens,
        "lemmas": lemmas,
        "entities": entities
    }

# -----------------------------
# Translate text (HuggingFace MarianMT)
# -----------------------------
# Initialize translation pipelines lazily
TRANSLATORS = {}

def translate(text: str, source_lang: str, target_lang: str) -> str:
    """
    Translate text from source_lang -> target_lang using MarianMT
    """
    # Skip if same language
    if source_lang == target_lang:
        return text 

    model_key = f"{source_lang}-{target_lang}"
    if model_key not in TRANSLATORS:
        # MarianMT model naming pattern: opus-mt-<src>-<tgt>
        model_name = f"facebook/mbart-large-50-many-to-many-mmt"
        try:
            TRANSLATORS[model_key] = pipeline("translation", model=model_name)
        except Exception as e:
            print(f"[translate] Failed to load {model_name}: {e}")
            return text

    translated = TRANSLATORS[model_key](text)
    return translated[0]['translation_text']

# 7️⃣ Example usage
if __name__ == "__main__":
    texts = [
        "Hello, how can I help you?",
        "Habari, naomba kujua huduma zako",
        "Bonjour, je veux connaître vos services"
    ]
    for t in texts:
        result = analyze_text(t)
        print(result)
