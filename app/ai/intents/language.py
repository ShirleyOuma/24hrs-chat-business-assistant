
# from services.nlp import detect_language
from sessions.session import SessionState
from sessions.ai_memory import SESSION_MEMORY
from services.nlp_multilingual import detect_language_, analyze_text, translate, SUPPORTED_LANGUAGES
from ai.llm_client import run_llm
from ai.intent_detector import detect_intent
SUPPORTED_LANGUAGES = {
    "en": "English",
    "sw": "Swahili",
    "fr": "French",
    "es": "Spanish",
    "ar": "Arabic"
}

def detect_text_language_bilingual(text: str) -> str:
    """
    Detect the user's language and return a bilingual response.
    English + detected language.
    """
    instructions_en=""
    instructions_in_detected=""

    detected = detect_language_(text)
    print(f"[detect_text_language_bilingual] Detected language: {detected}")

    if not detected or detected not in SUPPORTED_LANGUAGES:
        instructions_en="⚠️ Sorry, I couldn’t detect the language you’re using. Please try again."
        # Return bilingual response
        bilingual_response = (
            f"{instructions_en}\n\n"
            # f"English (your message translated): {text_in_en}\n"
            # f"{SUPPORTED_LANGUAGES[detected]} (original): {text}\n"
            f"{instructions_in_detected}"  # optional: instructions in detected language
        )

        return bilingual_response

    # Optional: Translate English instructions to detected language
    instructions_en = f"I detected **{SUPPORTED_LANGUAGES[detected]}**. Would you like to continue in English or {SUPPORTED_LANGUAGES[detected]}?"
    try:
        
        instructions_in_detected = translate(instructions_en, detected, "fr")

    except Exception as e:
        print(f"[Translation error]: {e}")
        instructions_in_detected = instructions_en  # fallback

    # Return bilingual response
    bilingual_response = (
        f"{instructions_en}\n\n"
        # f"English (your message translated): {text_in_en}\n"
        # f"{SUPPORTED_LANGUAGES[detected]} (original): {text}\n"
        f"{instructions_in_detected}"  # optional: instructions in detected language
    )

    return bilingual_response

def translate_with_llm(
    text: str,
    source_lang: str,
    target_lang: str = "en"
) -> str:
    """
    Translate text using LLM
    """

    if source_lang == target_lang:
        return text

    source_name = SUPPORTED_LANGUAGES.get(source_lang, source_lang)
    target_name = SUPPORTED_LANGUAGES.get(target_lang, target_lang)

    prompt = f"""
        You are a professional translator.

        Translate the following text accurately.
        Preserve meaning, tone, and intent.
        Do NOT explain.
        Do NOT add extra text.

        Source language: {source_name}
        Target language: {target_name}

        Text:
        {text}
        """

    try:
        translated = run_llm(prompt)
        return translated.strip()
    except Exception as e:
        print(f"[translate_with_llm] Translation failed: {e}")
        return text


# -------------------------------------------------------------------
# High-level helper (used by chatbot)
# -------------------------------------------------------------------

def normalize_user_message(text: str, target_lang: str = "en") -> dict:
    """
    Detect language and translate message to target language.
    Returns structured result for chatbot pipeline.
    """

    detected_lang = detect_text_language(text)

    translated_text = translate_with_llm(
        text=text,
        source_lang=detected_lang,
        target_lang=target_lang
    )

    return {
        "original_text": text,
        "translated_text": translated_text,
        "detected_language": detected_lang,
        "target_language": target_lang,
    }

def process_user_message(text: str, session_id: str):
    # 1️⃣ Detect language
    lang = detect_language(text)
    if not lang:
        return {
            "intent": "language_error",
            "response": "⚠️ Sorry, I couldn’t detect the language you’re using."
        }

    # 2️⃣ Detect intent (ORIGINAL TEXT — no translation)
    intent, confidence = detect_intent(text)

    # 3️⃣ Confidence guard
    if confidence < 0.35:
        return {
            "intent": "low_confidence",
            "language": lang,
            "response": (
                "I’m not fully sure I understood. "
                "Could you please clarify your request?"
            )
        }

    # 4️⃣ Generate response in English
    response_en = generate_intent_response(intent, session_id)

    # 5️⃣ Translate ONLY the response if needed
    if lang != "en":
        response_translated = translate_with_llm(
            text=response_en,
            source_lang="English",
            target_lang=SUPPORTED_LANGUAGES[lang]
        )
        return {
            "intent": intent,
            "confidence": confidence,
            "language": lang,
            "response": response_translated,
            "meta": {
                "english": response_en
            }
        }

    # 6️⃣ English response
    return {
        "intent": intent,
        "confidence": confidence,
        "language": "en",
        "response": response_en
    }
