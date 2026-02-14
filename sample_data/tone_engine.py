# =========================================================================
# TONE ENGINE
# Detects and locks conversation tone: formal, casual, neutral
# Used across all bot responses for consistent brand voice
# =========================================================================

import re
from typing import Optional


# =========================================================================
# TONE PATTERNS
# =========================================================================

FORMAL_INDICATORS = {
    "en": [
        "good morning", "good afternoon", "good evening",
        "i would like", "i would appreciate", "could you please",
        "i am writing", "kindly", "dear", "sincerely",
        "i require", "please assist", "i wish to",
        "may i", "would you", "i need assistance",
        "sir", "madam", "good day"
    ],
    "sw": [
        "habari za asubuhi", "habari za mchana", "habari za jioni",
        "nataka msaada", "tafadhali nisaidie", "ningependa",
        "naomba", "ninaomba", "shikamoo"
    ],
    "fr": [
        "bonjour", "bonsoir", "je voudrais", "pourriez-vous",
        "je vous prie", "s'il vous plaît", "madame", "monsieur",
        "veuillez", "je souhaite"
    ],
    "ar": [
        "صباح الخير", "مساء الخير", "أود", "من فضلك",
        "أرجو", "حضرتك", "سيادتك"
    ],
    "es": [
        "buenos días", "buenas tardes", "buenos noches",
        "me gustaría", "podría usted", "por favor",
        "le agradecería", "estimado"
    ]
}

CASUAL_INDICATORS = {
    "en": [
        "hey", "hi", "yo", "sup", "what's up", "hiya",
        "yeah", "yep", "nope", "gonna", "wanna", "gotta",
        "lemme", "gimme", "dunno", "kinda", "sorta",
        "lol", "omg", "btw", "tbh", "asap"
    ],
    "sw": [
        "mambo", "vipi", "niaje", "sasa", "poa",
        "fiti", "cool", "sawa sawa", "haya"
    ],
    "fr": [
        "salut", "coucou", "ouais", "nan", "ch'sais pas",
        "sympa", "cool", "ok"
    ],
    "ar": [
        "هاي", "هلو", "تمام", "ماشي", "يلا"
    ],
    "es": [
        "hola", "qué tal", "qué pasa", "qué onda",
        "dale", "buenas", "chao", "vale"
    ]
}

# =========================================================================
# TONE-AWARE RESPONSE TEMPLATES
# =========================================================================

TONE_RESPONSES = {
    "greeting": {
        "formal": {
            "en": "Good day! Thank you for contacting us. How may I assist you today?",
            "sw": "Habari! Asante kwa kuwasiliana nasi. Ninawezaje kukusaidia leo?",
            "fr": "Bonjour! Merci de nous avoir contacté. Comment puis-je vous aider aujourd'hui?",
            "ar": "مرحباً! شكراً للتواصل معنا. كيف يمكنني مساعدتك اليوم؟",
            "es": "¡Buenos días! Gracias por contactarnos. ¿En qué puedo asistirle hoy?"
        },
        "casual": {
            "en": "Hey! 👋 Great to hear from you! What can I help you with?",
            "sw": "Mambo! 👋 Habari! Nikuambie nini leo?",
            "fr": "Salut! 👋 Ravi de vous voir! Comment je peux vous aider?",
            "ar": "مرحبا! 👋 أهلاً! كيف أساعدك؟",
            "es": "¡Hola! 👋 ¡Qué bueno verte! ¿En qué te ayudo?"
        },
        "neutral": {
            "en": "Hello! Thank you for reaching out. How can I help you today?",
            "sw": "Habari! Asante kwa kuwasiliana. Ninaweza kukusaidia vipi leo?",
            "fr": "Bonjour! Merci de nous contacter. Comment puis-je vous aider?",
            "ar": "مرحباً! شكراً للتواصل. كيف يمكنني مساعدتك؟",
            "es": "¡Hola! Gracias por contactarnos. ¿Cómo puedo ayudarte?"
        }
    },
    "anything_else": {
        "formal": {
            "en": "Is there anything else I may assist you with?",
            "sw": "Je, kuna kitu kingine ambacho ninaweza kukusaidia?",
            "fr": "Y a-t-il autre chose que je puisse faire pour vous?",
            "ar": "هل هناك أي شيء آخر يمكنني مساعدتك به؟",
            "es": "¿Hay algo más en que pueda asistirle?"
        },
        "casual": {
            "en": "Anything else I can help with? 😊",
            "sw": "Kuna kingine? 😊",
            "fr": "Autre chose? 😊",
            "ar": "شيء آخر؟ 😊",
            "es": "¿Algo más? 😊"
        },
        "neutral": {
            "en": "Is there anything else I can help you with?",
            "sw": "Je, kuna kingine ninachoweza kukusaidia?",
            "fr": "Y a-t-il autre chose que je peux faire pour vous?",
            "ar": "هل هناك أي شيء آخر يمكنني مساعدتك به؟",
            "es": "¿Hay algo más en lo que pueda ayudarte?"
        }
    },
    "fallback": {
        "formal": {
            "en": "I apologize, but I was unable to understand your inquiry. Could you please rephrase your question?",
            "sw": "Samahani, sikuweza kuelewa swali lako. Tafadhali jaribu kuuliza tena kwa njia tofauti.",
            "fr": "Je m'excuse, je n'ai pas compris votre demande. Pourriez-vous reformuler votre question?",
            "ar": "أعتذر، لم أتمكن من فهم استفساركم. هل يمكنكم إعادة صياغة السؤال؟",
            "es": "Disculpe, no pude entender su consulta. ¿Podría reformular su pregunta?"
        },
        "casual": {
            "en": "Hmm, I didn't quite get that. Can you say it differently? 🤔",
            "sw": "Hmm, sijakuelewa vizuri. Unaweza kusema tena? 🤔",
            "fr": "Hmm, je n'ai pas bien compris. Tu peux redire ça? 🤔",
            "ar": "همم، لم أفهم جيداً. ممكن تقولها بطريقة أخرى؟ 🤔",
            "es": "Hmm, no entendí bien. ¿Puedes decirlo de otra forma? 🤔"
        },
        "neutral": {
            "en": "I'm not quite sure I understand. Could you tell me more?",
            "sw": "Sielewi kabisa. Unaweza kuniambia zaidi?",
            "fr": "Je ne suis pas sûr de comprendre. Pouvez-vous m'en dire plus?",
            "ar": "لست متأكداً من الفهم. هل يمكنك إخباري أكثر؟",
            "es": "No estoy seguro de entender. ¿Puedes contarme más?"
        }
    },
    "satisfaction_check": {
        "formal": {
            "en": "I trust this has addressed your enquiry. Was I able to assist you adequately today?",
            "sw": "Natumai nimeweza kujibu maswali yako. Je, nimekusaidia ipasavyo?",
            "fr": "J'espère avoir répondu à votre demande. Ai-je pu vous aider adéquatement?",
            "ar": "أتمنى أن يكون هذا قد أجاب على استفساركم. هل تمكنت من مساعدتكم؟",
            "es": "Espero haber respondido su consulta. ¿Pude asistirle adecuadamente?"
        },
        "casual": {
            "en": "Did that help? 😊 Happy with what you got?",
            "sw": "Imesaidia? 😊 Umeridhika?",
            "fr": "Ça t'a aidé? 😊 Tu es satisfait?",
            "ar": "هل ساعد ذلك؟ 😊 هل أنت راضٍ؟",
            "es": "¿Te ayudó? 😊 ¿Quedaste satisfecho?"
        },
        "neutral": {
            "en": "Was that helpful? Are you satisfied with the response?",
            "sw": "Je, ilikuwa ya msaada? Je, umeridhika na jibu?",
            "fr": "Était-ce utile? Êtes-vous satisfait de la réponse?",
            "ar": "هل كان ذلك مفيداً؟ هل أنت راضٍ عن الإجابة؟",
            "es": "¿Fue útil? ¿Está satisfecho con la respuesta?"
        }
    }
}


# =========================================================================
# TONE ENGINE CLASS
# =========================================================================

class ToneEngine:
    """
    Detects and manages conversation tone.
    Once tone is locked, it persists for the entire session.
    """

    @staticmethod
    def detect_tone(text: str, language: str = "en") -> str:
        """
        Detect tone from user input.
        Returns: 'formal', 'casual', or 'neutral'
        """
        text_lower = text.lower().strip()

        formal_score = 0
        casual_score = 0

        # Check formal indicators for this language
        for indicator in FORMAL_INDICATORS.get(language, []):
            if indicator in text_lower:
                formal_score += 2

        # Also check English formal indicators as fallback
        if language != "en":
            for indicator in FORMAL_INDICATORS.get("en", []):
                if indicator in text_lower:
                    formal_score += 1

        # Check casual indicators
        for indicator in CASUAL_INDICATORS.get(language, []):
            if indicator in text_lower:
                casual_score += 2

        # Also check English casual indicators as fallback
        if language != "en":
            for indicator in CASUAL_INDICATORS.get("en", []):
                if indicator in text_lower:
                    casual_score += 1

        # Check for formal punctuation patterns
        if re.search(r'[A-Z][a-z]', text):  # Proper capitalization
            formal_score += 1
        if text.endswith('?') or text.endswith('.'):  # Proper punctuation
            formal_score += 1

        # Determine tone
        if formal_score > casual_score and formal_score >= 2:
            return "formal"
        elif casual_score > formal_score and casual_score >= 2:
            return "casual"
        else:
            return "neutral"

    @staticmethod
    def get_tone_response(
        key: str,
        tone: str,
        language: str = "en",
        **kwargs
    ) -> str:
        """
        Get tone-aware response for a given key.

        Args:
            key: Response key (greeting, anything_else, fallback, satisfaction_check)
            tone: Tone (formal, casual, neutral)
            language: Language code
            **kwargs: Variables for string formatting

        Returns:
            Tone-aware translated response
        """
        # Get tone responses for this key
        tone_variants = TONE_RESPONSES.get(key, {})

        # Get the right tone (fallback to neutral)
        tone_map = tone_variants.get(tone, tone_variants.get("neutral", {}))

        # Get language response (fallback to English)
        text = tone_map.get(language, tone_map.get("en", ""))

        # Format with kwargs
        if kwargs:
            try:
                text = text.format(**kwargs)
            except KeyError:
                pass

        return text

    @staticmethod
    def lock_tone(session_state, tone: str):
        """Lock tone for the session"""
        if not session_state.tone_locked:
            session_state.detected_tone = tone
            session_state.tone_locked = True
            print(f"[TONE] Locked: {tone}")

    @staticmethod
    def resolve_tone(session_state, user_input: str, language: str = "en") -> str:
        """
        Resolve tone - use locked tone if available,
        otherwise detect from input.
        """
        # Use locked tone if available
        if session_state.tone_locked and hasattr(session_state, 'detected_tone'):
            return session_state.detected_tone

        # Detect from input
        tone = ToneEngine.detect_tone(user_input, language)

        # Lock it for the session
        ToneEngine.lock_tone(session_state, tone)

        return tone