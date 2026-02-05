# ai/llm_guard.py
SYSTEM_PROMPTS = {
    "en": "You are a business assistant. Answer ONLY about services, pricing, booking, support, or policies.",
    "sw": "Wewe ni msaidizi wa biashara. Jibu maswali kuhusu huduma, bei, booking au msaada pekee.",
    "fr": "Vous êtes un assistant d’entreprise. Répondez uniquement sur les services, tarifs, réservations ou assistance.",
    "ar": "أنت مساعد أعمال. أجب فقط عن الخدمات أو الأسعار أو الحجز أو الدعم."
}

# Define templates per intent
PROMPT_TEMPLATES = {
    "greeting": "dynamic_welcome",
    "pricing": "pricing_info",
    "booking": "booking_flow",
    "faq": "faq_answer",
    "business_overview": "business_overview",
    "list_services": "list_services",
    "service_details": "service_details",
    "talk_to_representative": "handoff",
    "out_of_scope": "generic_response"
}

AI_DOMAIN_RESPONSES = {
    "en": {
        "out_of_scope": "I can only help with our services, pricing, bookings, or support.",
        "services": "We offer professional services tailored to your needs.",
        "pricing": "Our pricing depends on the service you choose. Would you like details?",
        "booking": "I can help you book an appointment. Please tell me your preferred date.",
        "support": "Our support team is ready to assist you.",
        "handoff": "I will connect you to a representative."
    },

    "sw": {
        "out_of_scope": "Naweza kusaidia tu kuhusu huduma zetu, bei, au usaidizi.",
        "services": "Tunatoa huduma za kitaalamu kulingana na mahitaji yako.",
        "pricing": "Bei zetu hutegemea huduma unayochagua.",
        "booking": "Ninaweza kukusaidia kufanya booking. Tafadhali taja tarehe.",
        "support": "Timu yetu ya usaidizi iko tayari kukusaidia.",
        "handoff": "Nitakuunganisha na mwakilishi."
    },

    "fr": {
        "out_of_scope": "Je peux seulement vous aider concernant nos services, tarifs ou assistance.",
        "services": "Nous proposons des services professionnels adaptés à vos besoins.",
        "pricing": "Nos tarifs dépendent du service choisi. Souhaitez-vous plus de détails ?",
        "booking": "Je peux vous aider à réserver un rendez-vous.",
        "support": "Notre équipe d’assistance est prête à vous aider.",
        "handoff": "Je vais vous mettre en relation avec un représentant."
    },

    "ar": {
        "out_of_scope": "يمكنني المساعدة فقط في الخدمات أو الأسعار أو الدعم.",
        "services": "نحن نقدم خدمات احترافية مصممة حسب احتياجاتك.",
        "pricing": "تعتمد الأسعار على الخدمة التي تختارها.",
        "booking": "يمكنني مساعدتك في حجز موعد.",
        "support": "فريق الدعم لدينا جاهز لمساعدتك.",
        "handoff": "سأقوم بتحويلك إلى أحد ممثلي خدمة العملاء."
    }
}
