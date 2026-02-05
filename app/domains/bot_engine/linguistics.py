import importlib.util
import spacy
from typing import Optional
from spacy.language import Language
from transformers import pipeline
from app.core.nlp_multilingual import (LANG_MODELS, SUPPORTED_LANGUAGES, is_model_installed, get_lang_detector) 

from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.bot_engine.knowledge.language.main import GREETING_LANG_MAP

from app.domains.analytics.services import AnalyticsManager  # adjust import as needed

# -----------------------------
# LanguageLogic Class
# -----------------------------
class LanguageLogic:
    def __init__(
        self,
        db: AsyncSession,
        analytics: AnalyticsManager = AnalyticsManager
    ):
        self.db = db
        self.analytics = analytics
        self.translators = {}  # HuggingFace translation pipelines

    # -------------------------
    # Detect language
    # -------------------------
    async def detect_language(
        self,
        user_input: str,
        session_state=None,
        websocket=None,
        client_id=None
    ) -> str:
        """
        Detect language of user input and return ISO 639-1 code.

        Args:
            user_input (str): user input text
            session_state (Session, optional):Chat Session.
            websocket (websocket, optional): _description_. Defaults to None.
            client_id (uuid4, optional): client id. Defaults to None.

        Returns:
            str: Language code "en"
        """
        text_lower = user_input.strip().lower()

        # Check greetings map first
        if text_lower in GREETING_LANG_MAP:
            return GREETING_LANG_MAP[text_lower]

        # Use first available SpaCy model (fallback)
        nlp_model = next(iter(LANG_MODELS.values()), None)
        if not nlp_model:
            return "en"  # fallback

        try:
            doc = nlp_model(user_input)
            lang_info = getattr(doc._, "language", {})
            lang = lang_info.get("language", "en")
            score = lang_info.get("score", 0)

            if lang in LANG_MODELS and score > 0.5:
                return lang
            return "en"
        except Exception as e:
            print(f"[detect_language error] {e}")
            return "en"

    # -------------------------
    # Preprocess text
    # -------------------------
    def preprocess(self, text: str, lang: Optional[str] = None):
        lang = lang or "en"
        nlp_model = LANG_MODELS.get(lang, LANG_MODELS.get("en"))
        doc = nlp_model(text)
        return [token.lemma_.lower() for token in doc if not token.is_punct and not token.is_space]

    # -------------------------
    # Analyze text
    # -------------------------
    def analyze_text(self, text: str, lang: Optional[str] = None):
        lang = lang or "en"
        nlp_model = LANG_MODELS.get(lang, LANG_MODELS.get("en"))
        doc = nlp_model(text)
        return {
            "original": text,
            "language": lang,
            "tokens": [token.text for token in doc],
            "lemmas": [token.lemma_ for token in doc],
            "entities": [(ent.text, ent.label_) for ent in doc.ents]
        }

    # -------------------------
    # Translate text
    # -------------------------
    def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text using HuggingFace MarianMT"""
        if source_lang == target_lang:
            return text

        model_key = f"{source_lang}-{target_lang}"
        if model_key not in self.translators:
            try:
                # generic many-to-many model
                self.translators[model_key] = pipeline(
                    "translation", model="facebook/mbart-large-50-many-to-many-mmt"
                )
            except Exception as e:
                print(f"[translate] Failed to load translator: {e}")
                return text

        try:
            translated = self.translators[model_key](text)
            return translated[0]["translation_text"]
        except Exception as e:
            print(f"[translate] Translation error: {e}")
            return text


# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    ll = LanguageLogic(db=None)  # db not needed for test
    examples = [
        "Hello, how can I help you?",
        "Habari, naomba kujua huduma zako",
        "Bonjour, je veux connaître vos services"
    ]
    for t in examples:
        lang = ll.detect_language(t)
        analysis = ll.analyze_text(t, lang)
        print(f"[{lang}] {analysis}")
