# =========================================================================
# LANGUAGE DETECTION & TRANSLATIONS - ENHANCED VERSION
# Supports: English, Swahili, French, Arabic, Spanish
# =========================================================================

# Language codes
LANG_MAP = {
    "en": "english",
    "sw": "swahili",
    "fr": "french",
    "ar": "arabic",
    "es": "spanish"
}

GREETING_LANG_MAP = {
    "en": {
        "morning": "Good morning",
        "afternoon": "Good afternoon",
        "evening": "Good evening",
        "night": "Good evening"
    },
    "sw": {
        "morning": "Habari za asubuhi",
        "afternoon": "Habari za mchana",
        "evening": "Habari za jioni",
        "night": "Habari za usiku"
    },
    "fr": {
        "morning": "Bonjour",
        "afternoon": "Bon après-midi",
        "evening": "Bonsoir",
        "night": "Bonsoir"
    },
    "ar": {
        "morning": "صباح الخير",
        "afternoon": "مساء الخير",
        "evening": "مساء الخير",
        "night": "مساء الخير"
    },
    "es": {
        "morning": "Buenos días",
        "afternoon": "Buenas tardes",
        "evening": "Buenas noches",
        "night": "Buenas noches"
    }
}

# =========================================================================
# CONFIRMATION WORDS (Yes/No in all languages)
# =========================================================================

POSITIVE_CONFIRMATIONS = {
    "en": ["yes", "yeah", "yep", "sure", "ok", "okay", "yup", "absolutely", "correct", "right", "true", "affirmative", "indeed", "for sure"],
    "sw": ["ndio", "ndiyo", "sawa", "poa", "kabisa", "naam", "ndiyo kabisa", "eeh", "ehe"],
    "fr": ["oui", "ouais", "d'accord", "ok", "bien sûr", "exact", "tout à fait", "certainement"],
    "ar": ["نعم", "اي", "طيب", "جمام", "صح", "موافق", "أكيد"],
    "es": ["sí", "si", "claro", "vale", "ok", "exacto", "correcto", "seguro"]
}

NEGATIVE_CONFIRMATIONS = {
    "en": ["no", "nope", "nah", "not really", "negative", "never", "incorrect", "nay"],
    "sw": ["hapana", "la", "siyo", "sivyo", "hapana kabisa", "aaah"],
    "fr": ["non", "pas du tout", "jamais", "négatif"],
    "ar": ["لا", "ابدا", "مش", "لأ"],
    "es": ["no", "nunca", "para nada", "negativo"]
}

# =========================================================================
# LANGUAGE DETECTOR CLASS - ENHANCED
# =========================================================================

import re

class LanguageDetector:
    """
    Detect language from user input.
    Supports: English, Swahili, French, Arabic, Spanish
    """

    @staticmethod
    def detect(text: str) -> str:
        """
        Detect language from text - ULTRA STRICT word matching.
        Returns: 'en', 'sw', 'fr', 'ar', or 'es'
        """
        text_lower = text.lower().strip()
        
        # 1. Check for Arabic script
        if re.search(r'[\u0600-\u06FF]', text):
            return "ar"

        # 2. Swahili - word boundary matching
        swahili_words = [
            "habari", "mambo", "sasa", "asante", "ndio", "ndiyo", 
            "hapana", "kwaheri", "karibu", "nataka", "nina",
            "gani", "nini", "lini", "wapi", "bei", "ngapi",
            "mnatoa", "mnafanya", "mnafungua", "mnasaidia", "mnakubali",
            "huduma", "bidhaa", "sawa", "poa", "vipi"
        ]
        
        for word in swahili_words:
            if re.search(r'\b' + re.escape(word) + r'\b', text_lower):
                return "sw"
        
        # 3. French - STRICT complete phrases only
        french_phrases = [
            "bonjour", "bonsoir", "merci beaucoup", "s'il vous plaît",
            "excusez-moi", "pardon", "au revoir", "comment allez-vous",
            "je veux", "j'ai besoin", "pouvez-vous", "quel est",
            "vous êtes", "vous avez", "où êtes", "où sont", "où se",
            "quels services", "quelles sont", "quel est", "quelle est",
            "comment", "combien", "pourquoi", "qu'est-ce",
            "je suis", "nous sommes", "ils sont", "c'est", "est-ce",
            "notre", "votre", "notre équipe", "nos services",
            "merci", "s'il", "avec", "pour", "dans", "sur", "par"
        ]
        
        for phrase in french_phrases:
            if re.search(r'\b' + re.escape(phrase) + r'\b', text_lower):
                return "fr"
        
        # 4. Spanish - STRICT complete phrases only
        spanish_phrases = [
            "hola", "gracias", "buenos días", "buenas tardes", "buenas noches",
            "qué tal", "cómo estás", "por favor", "muchas gracias"
        ]
        
        for phrase in spanish_phrases:
            if re.search(r'\b' + re.escape(phrase) + r'\b', text_lower):
                return "es"
        
        # 5. DEFAULT TO ENGLISH
        return "en"

    @staticmethod
    def is_swahili(text: str) -> bool:
        """Quick check if text is Swahili"""
        return LanguageDetector.detect(text) == "sw"

    @staticmethod
    def is_arabic(text: str) -> bool:
        """Quick check if text is Arabic"""
        return LanguageDetector.detect(text) == "ar"

    @staticmethod
    def is_french(text: str) -> bool:
        """Quick check if text is French"""
        return LanguageDetector.detect(text) == "fr"

    @staticmethod
    def is_spanish(text: str) -> bool:
        """Quick check if text is Spanish"""
        return LanguageDetector.detect(text) == "es"


# =========================================================================
# CONFIRMATION HANDLER
# =========================================================================

class ConfirmationHandler:
    """
    Handle yes/no/maybe responses in multiple languages
    """

    @staticmethod
    def is_positive(text: str, language: str = "en") -> bool:
        """Check if text is a positive confirmation (yes)"""
        text_lower = text.lower().strip()

        # Check in specified language
        if text_lower in POSITIVE_CONFIRMATIONS.get(language, []):
            return True

        # Fallback: check in all languages
        for lang_confirmations in POSITIVE_CONFIRMATIONS.values():
            if text_lower in lang_confirmations:
                return True

        return False

    @staticmethod
    def is_negative(text: str, language: str = "en") -> bool:
        """Check if text is a negative confirmation (no)"""
        text_lower = text.lower().strip()

        # Check in specified language
        if text_lower in NEGATIVE_CONFIRMATIONS.get(language, []):
            return True

        # Fallback: check in all languages
        for lang_confirmations in NEGATIVE_CONFIRMATIONS.values():
            if text_lower in lang_confirmations:
                return True

        return False

    @staticmethod
    def is_confirmation(text: str, language: str = "en") -> bool:
        """Check if text is any kind of confirmation (yes or no)"""
        return (
            ConfirmationHandler.is_positive(text, language) or
            ConfirmationHandler.is_negative(text, language)
        )


# =========================================================================
# RESPONSE TRANSLATIONS - COMPREHENSIVE
# =========================================================================

TRANSLATIONS = {
    # Greetings
    "greeting_first_time": {
        "en": "Hello {name}! Thank you for reaching out! I'm here to help you with any enquiry or connect you to our team. What can I assist you with today?",
        "sw": "Habari {name}! Asante kwa kuwasiliana! Niko hapa kukusaidia na hoja yoyote au kukuunganisha na timu yetu. Ninaweza kukusaidia vipi leo?",
        "fr": "Bonjour {name}! Merci de nous avoir contacté! Je suis là pour vous aider avec toute demande ou vous connecter à notre équipe. Comment puis-je vous aider aujourd'hui?",
        "ar": "مرحبا {name}! شكرا للتواصل معنا! أنا هنا لمساعدتك في أي استفسار أو توصيلك بفريقنا. كيف يمكنني مساعدتك اليوم؟",
        "es": "¡Hola {name}! ¡Gracias por contactarnos! Estoy aquí para ayudarte con cualquier consulta o conectarte con nuestro equipo. ¿En qué puedo asistirte hoy?"
    },

    # Follow-up questions
    "faq_followup": {
        "en": "Does this answer your question?",
        "sw": "Je, hii inajibu swali lako?",
        "fr": "Cela répond-il à votre question?",
        "ar": "هل هذا يجيب على سؤالك؟",
        "es": "¿Esto responde a tu pregunta?"
    },

    "service_followup": {
        "en": "Would you like to discuss any of these further with our team?",
        "sw": "Je, ungependa kujadili yoyote ya hizi zaidi na timu yetu?",
        "fr": "Souhaitez-vous discuter de l'un de ces éléments avec notre équipe?",
        "ar": "هل ترغب في مناقشة أي من هذه مع فريقنا؟",
        "es": "¿Te gustaría discutir alguno de estos con nuestro equipo?"
    },

    # Lead capture
    "ask_name": {
        "en": "May I have your name?",
        "sw": "Naweza kupata jina lako?",
        "fr": "Puis-je avoir votre nom?",
        "ar": "هل يمكنني الحصول على اسمك؟",
        "es": "¿Puedo tener tu nombre?"
    },

    "ask_contact": {
        "en": "Thanks {name}! What's the best way to reach you - email or phone number?",
        "sw": "Asante {name}! Njia bora ya kukufikia ni nini - barua pepe au nambari ya simu?",
        "fr": "Merci {name}! Quel est le meilleur moyen de vous joindre - email ou numéro de téléphone?",
        "ar": "شكرا {name}! ما هي أفضل طريقة للوصول إليك - البريد الإلكتروني أو رقم الهاتف؟",
        "es": "¡Gracias {name}! ¿Cuál es la mejor manera de contactarte - correo electrónico o número de teléfono?"
    },

    "confirm_inquiry": {
    "en": "Great! Is there anything specific you'd like our team to know about your request?",
    "sw": "Vizuri! Je, kuna kitu maalum ungependa timu yetu ijue kuhusu ombi lako?",
    "fr": "Parfait! Y a-t-il quelque chose de spécifique que vous souhaitez que notre équipe sache?",
    "es": "¡Perfecto! ¿Hay algo específico que quieras que nuestro equipo sepa?",
    "ar": "رائع! هل هناك شيء محدد تود أن يعرفه فريقنا عن طلبك؟"
    },

    "lead_confirmed": {
        "en": "Thanks {name}! Our team will reach out to you at {contact} within 24 hours. Is there anything else I can help you with right now?",
        "sw": "Asante {name}! Timu yetu itawasiliana nawe kwenye {contact} ndani ya masaa 24. Je, kuna kingine ninachoweza kukusaidia sasa?",
        "fr": "Merci {name}! Notre équipe vous contactera à {contact} dans les 24 heures. Y a-t-il autre chose que je peux faire pour vous maintenant?",
        "ar": "شكرا {name}! سيتواصل فريقنا معك على {contact} خلال 24 ساعة. هل هناك أي شيء آخر يمكنني مساعدتك به الآن؟",
        "es": "¡Gracias {name}! Nuestro equipo se pondrá en contacto contigo en {contact} dentro de 24 horas. ¿Hay algo más en lo que pueda ayudarte ahora?"
    },

    # Fallbacks
    "fallback_1": {
        "en": "I'm not quite sure I understand your question. Could you tell me more about what you're looking for?",
        "sw": "Sielewi kabisa swali lako. Unaweza kuniambia zaidi kuhusu unachotafuta?",
        "fr": "Je ne suis pas sûr de comprendre votre question. Pouvez-vous m'en dire plus sur ce que vous cherchez?",
        "ar": "لست متأكداً من فهمي لسؤالك. هل يمكنك إخباري المزيد عما تبحث عنه؟",
        "es": "No estoy seguro de entender tu pregunta. ¿Podrías decirme más sobre lo que buscas?"
    },

    "anything_else": {
        "en": "Is there anything else I can help you with?",
        "sw": "Je, kuna kingine ninachoweza kukusaidia?",
        "fr": "Y a-t-il autre chose que je peux faire pour vous?",
        "ar": "هل هناك أي شيء آخر يمكنني مساعدتك به؟",
        "es": "¿Hay algo más en lo que pueda ayudarte?"
    },

    "closing": {
        "en": "Great! Feel free to reach out anytime. Have a great day!",
        "sw": "Vizuri! Jisikie huru kuwasiliana wakati wowote. Siku njema!",
        "fr": "Super! N'hésitez pas à nous contacter à tout moment. Bonne journée!",
        "ar": "رائع! لا تتردد في التواصل في أي وقت. يوم سعيد!",
        "es": "¡Genial! No dudes en contactarnos en cualquier momento. ¡Que tengas un gran día!"
    }
}


def get_translation(key: str, language: str = "en", **kwargs) -> str:
    """
    Get translated text for a given key.

    Args:
        key: Translation key (e.g., 'ask_name', 'faq_followup')
        language: Language code (en, sw, fr, ar, es)
        **kwargs: Variables to format into the translation (e.g., name="Shirley")
    
    Returns:
        Translated and formatted string
    """
    translations = TRANSLATIONS.get(key, {})
    text = translations.get(language, translations.get("en", ""))

    # Format with provided variables
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass  # If formatting fails, return unformatted text

    return text


# =========================================================================
# TESTING
# =========================================================================

if __name__ == "__main__":
    print("=== Language Detection Tests ===")
    tests = [
        ("Hello", "en"),
        ("Habari yako", "sw"),
        ("Bonjour", "fr"),
        ("مرحبا", "ar"),
        ("Hola", "es"),
        ("Nataka huduma", "sw"),
        ("Je veux aide", "fr"),
        ("Mnatoa huduma gani", "sw"),
        ("Bei gani", "sw"),
    ]

    for text, expected in tests:
        detected = LanguageDetector.detect(text)
        status = "✓" if detected == expected else "✗"
        print(f"{status} '{text}' → {detected} (expected {expected})")

    print("\n=== Confirmation Tests ===")
    conf_tests = [
        ("yes", "en", True, False),
        ("ndio", "sw", True, False),
        ("no", "en", False, True),
        ("hapana", "sw", False, True),
    ]

    for text, lang, exp_pos, exp_neg in conf_tests:
        is_pos = ConfirmationHandler.is_positive(text, lang)
        is_neg = ConfirmationHandler.is_negative(text, lang)
        status = "✓" if (is_pos == exp_pos and is_neg == exp_neg) else "✗"
        print(f"{status} '{text}' ({lang}) → Positive:{is_pos}, Negative:{is_neg}")

    print("\n=== Translation Tests ===")
    print(get_translation("ask_name", "en"))
    print(get_translation("ask_name", "sw"))
    print(get_translation("ask_contact", "en", name="Shirley"))