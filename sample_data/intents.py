# Complete Intent Definitions - MULTILINGUAL VERSION
# Supports: English, Swahili, French, Arabic, Spanish
# This file defines all conversation intents with comprehensive multilingual patterns

INTENTS = [
    
    # SYSTEM INTENTS
    

    {
        "tag": "greeting",
        "domain": "system",
        "patterns": [
            # English
            "hi", "hello", "hey", "good morning", "good afternoon", 
            "good evening", "hey there", "what's up", "howdy", 
            "greetings", "yo", "sup", "hi there", "hello there",
            "good day", "hiya", "heya",

            # Swahili - COMPREHENSIVE
            "habari", "habari yako", "habari za asubuhi", "habari za mchana",
            "habari za jioni", "habari za usiku", "mambo", "mambo vipi",
            "vipi", "sasa", "niaje", "shikamoo", "hujambo", "sijambo",
            "salamu", "hodi", "habari gani", "mambo safi", "poa",
            "habari zako", "u poa", "uko poa", "uko aje",
            
            # French
            "bonjour", "salut", "bonsoir", "bon matin", "bon après-midi", 
            "coucou", "allô", "bonne journée", "bonne soirée",
            "comment allez-vous", "comment vas-tu", "ça va",
            
            # Spanish
            "hola", "buenos días", "buenas tardes", "buenas noches", 
            "qué tal", "cómo estás", "saludos", "qué pasa",
            "qué onda", "buenas",
            
            # Arabic
            "مرحبا", "السلام عليكم", "صباح الخير", "مساء الخير",
            "أهلا", "أهلا وسهلا", "كيف حالك", "كيف الحال",
            "صباح النور", "مساء النور"
        ],
        "response_type": "dynamic",
        "prompt_template": "dynamic_welcome",
        "requires_rag": False,
        "requires_confirmation": False,
        "slots": [
            {
                "name": "time_of_day",
                "type": "enum",
                "values": ["morning", "afternoon", "evening", "night"],
                "required": False,
                "question": "How may I help you today?"
            },
            {
                "name": "user_name",
                "type": "string",
                "required": False,
                "question": "May I have your name?"
            },
            {
                "name": "politeness",
                "type": "enum",
                "values": ["casual", "formal"],
                "required": False
            }
        ]
    },

    {
        "tag": "goodbye",
        "domain": "system",
        "patterns": [
            # English
            "bye", "goodbye", "see you", "thanks", "thank you",
            "that's all", "that's it", "i'm good", "no thanks",
            "have a good day", "take care", "later", "catch you later",
            "farewell", "see ya", "peace out", "ciao",

            # Swahili
            "kwaheri", "tutaonana", "asante", "asante sana",
            "sawa", "ni sawa", "nashukuru", "baadaye",
            "tuonane", "pole", "haya sawa", "nimeridhika",
            "ahsante", "kwa heri", "tutaonana baadaye",

            # French
            "au revoir", "à bientôt", "merci", "merci beaucoup",
            "salut", "à plus tard", "bonne journée", "bonne soirée",
            "adieu", "à la prochaine", "ciao",

            # Spanish
            "adiós", "hasta luego", "gracias", "chao",
            "nos vemos", "hasta pronto", "hasta la vista",
            "que tengas buen día", "muchas gracias",

            # Arabic
            "مع السلامة", "شكرا", "إلى اللقاء", "وداعا",
            "شكرا جزيلا", "في أمان الله", "باي"
        ],
        "response_type": "static",
        "response": "Great! Feel free to reach out anytime. Have a great day!"
    },

    {
        "tag": "confirmation_response",
        "domain": "system",
        "confidence": 0.25,
        "patterns": [
            # English - Positive
            "yes", "yeah", "yep", "sure", "ok", "okay", "correct",
            "right", "affirmative", "absolutely", "definitely",
            "of course", "indeed", "yup", "uh huh", "for sure",

            # English - Negative
            "no", "nope", "nah", "not really", "incorrect",
            "wrong", "cancel", "never", "negative", "nay",

            # English - Uncertain
            "maybe", "later", "i don't know", "what do you mean",
            "not sure", "perhaps", "possibly",

            # Swahili
            "ndio", "ndiyo", "sawa", "poa", "kabisa", "naam",
            "ndiyo kabisa", "hapana", "la", "siyo", "sivyo",
            "pengine", "labda", "sijui", "nadhani",

            # French
            "oui", "ouais", "d'accord", "non", "pas du tout",
            "peut-être", "bien sûr", "certainement", "jamais",

            # Spanish
            "sí", "si", "claro", "vale", "no", "para nada",
            "tal vez", "quizás", "seguro", "nunca",

            # Arabic
            "نعم", "طيب", "جمام", "لا", "ابدا", "ربما",
            "أكيد", "بالتأكيد", "موافق"
        ],
        "slots": {
            "confirmation": {
                "type": "enum",
                "values": ["yes", "no", "other"]
            }
        }
    },

    {
        "tag": "human_handoff",
        "domain": "system",
        "patterns": [
            # English
            "I want to speak to a human",
            "Can I talk to an agent?",
            "Connect me with support",
            "I need help from a person",
            "talk to someone",
            "speak to a person",
            "connect me to your team",
            "let me talk to a real person",
            "i need a human",
            "can i speak to someone",
            "transfer me",
            "get me an agent",
            "speak to support",
            "i want a person",
            "connect me to someone",

            # Swahili
            "nataka kuzungumza na mtu",
            "nataka mtu",
            "niongee na mtu",
            "nipatie mtu",
            "msaada wa mtu",
            "nipe agent",
            "nataka kusema na mtu",
            "niwasiliane na mtu",
            "nataka kuongea na binadamu",
            "nipe msaada wa mtu",
            "nataka customer service",

            # French
            "je veux parler à une personne",
            "connectez-moi à un agent",
            "j'ai besoin d'aide humaine",
            "puis-je parler à quelqu'un",
            "je veux un humain",
            "agent s'il vous plaît",
            "parler à support",

            # Spanish
            "quiero hablar con una persona",
            "necesito un agente",
            "conéctame con soporte",
            "hablar con alguien",
            "quiero un humano",
            "transferir a agente",

            # Arabic
            "أريد التحدث مع شخص",
            "احتاج وكيل",
            "اتصل بي بشخص",
            "أريد مساعدة بشرية",
            "تحويلي لوكيل"
        ],
        "response_type": "direct",
        "requires_rag": False,
        "prompt_template": "dynamic_handoff",
        "priority": "high",
        "slots": [
            {
                "name": "urgency",
                "type": "enum",
                "values": ["low", "medium", "high"],
                "required": False,
                "question": "How urgent is your request?"
            },
            {
                "name": "topic",
                "type": "string",
                "required": False,
                "question": "What would you like help with?"
            },
            {
                "name": "user_name",
                "type": "string",
                "required": True,
                "question": "May I have your name?"
            },
            {
                "name": "contact",
                "type": "string",
                "required": True,
                "question": "What's the best way to reach you - email or phone?"
            }
        ]
    },

    
    # FAQ INTENTS - Business Information
    

    {
        "tag": "business_hours",
        "domain": "business_info",
        "patterns": [
            # English
            "what time do you operate",
            "when are you open",
            "are you open today",
            "what time do you close",
            "business hours",
            "working hours",
            "opening hours",
            "when do you open",
            "what are your hours",
            "do you open on weekends",
            "opening time",
            "closing time",
            "operation hours",
            
            # Swahili
            "mnafungua saa ngapi",
            "je mnafungua saa ngapi",
            "mnafungua lini",
            "mnafunga saa ngapi",
            "saa za kazi",
            "saa za kufungua",
            "mnafanya kazi saa ngapi",
            "mko wazi lini",
            "mko wazi leo",
            "saa za biashara",
            "mnafungua wiki",
            "mnafanya kazi jumamosi",
            "mnafungua jumapili",
            
            # French
            "quelles sont vos heures d'ouverture",
            "à quelle heure ouvrez-vous",
            "êtes-vous ouverts aujourd'hui",
            "heures de travail",
            "horaires d'ouverture",
            "fermez-vous à quelle heure",
            "ouvert le weekend",
            
            # Spanish
            "qué horario tienen",
            "a qué hora abren",
            "están abiertos hoy",
            "horario de trabajo",
            "hora de apertura",
            "cuándo cierran",
            "abren los fines de semana",
            
            # Arabic
            "ما هي ساعات العمل",
            "متى تفتحون",
            "هل مفتوح اليوم",
            "وقت الافتتاح",
            "متى تغلقون",
            "ساعات الدوام"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-001",
        "requires_rag": True
    },

    {
        "tag": "holiday_hours",
        "domain": "business_info",
        "patterns": [
            # English
            "are you open on holidays",
            "what are your holiday hours",
            "will you be open on christmas",
            "do you work on public holidays",
            "holiday schedule",
            "open on new year",
            "working on easter",
            
            # Swahili
            "mnafungua siku za likizo",
            "mnafanya kazi siku za sikukuu",
            "je mko wazi christmas",
            "mnafungua new year",
            "saa za likizo",
            "ratiba ya sikukuu",
            
            # French
            "ouvert les jours fériés",
            "horaires pendant les vacances",
            "ouverts à noël",
            "travaillez-vous les jours fériés",
            
            # Spanish
            "abren en días festivos",
            "horario en vacaciones",
            "abiertos en navidad",
            "trabajan en feriados",
            
            # Arabic
            "هل مفتوح في العطلات",
            "ساعات العمل في الإجازات",
            "مفتوح في عيد الميلاد"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-002",
        "requires_rag": True
    },

    {
        "tag": "after_hours",
        "domain": "business_info",
        "patterns": [
            # English
            "do you have emergency services",
            "can i reach you after hours",
            "what if i need help outside business hours",
            "emergency contact",
            "urgent after hours",
            "24/7 support",
            "available after closing",
            
            # Swahili
            "mnasaidia baada ya saa za kazi",
            "kuna emergency services",
            "msaada wa haraka",
            "niweze kuwafikia usiku",
            "support ya usiku",
            "mnafanya kazi 24/7",
            
            # French
            "services d'urgence",
            "vous joindre après les heures",
            "aide en dehors des heures",
            "support 24/7",
            "disponible après fermeture",
            
            # Spanish
            "servicios de emergencia",
            "contactar fuera de horario",
            "ayuda urgente",
            "soporte 24/7",
            
            # Arabic
            "خدمات الطوارئ",
            "الاتصال بعد ساعات العمل",
            "مساعدة عاجلة",
            "دعم على مدار الساعة"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-003",
        "requires_rag": True
    },

    {
        "tag": "location",
        "domain": "business_info",
        "patterns": [
            # English
            "where are you located",
            "what's your address",
            "how do i find you",
            "where is your office",
            "branches",
            "office locations",
            "physical address",
            "where can i find you",
            "location",
            
            # Swahili
            "mko wapi",
            "anwani yenu",
            "ofisi iko wapi",
            "mna matawi wapi",
            "mahali mlipo",
            "ninaweza kuwapata wapi",
            "location yenu",
            "niweze kukupata wapi",
            "uko area gani",
            
            # French
            "où êtes-vous situés",
            "quelle est votre adresse",
            "comment vous trouver",
            "où est votre bureau",
            "emplacements",
            "succursales",
            
            # Spanish
            "dónde están ubicados",
            "cuál es su dirección",
            "cómo los encuentro",
            "dónde está su oficina",
            "ubicaciones",
            "sucursales",
            
            # Arabic
            "أين موقعكم",
            "ما هو عنوانكم",
            "كيف أجدكم",
            "أين مكتبكم",
            "الفروع",
            "المواقع"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-004",
        "requires_rag": True
    },

    {
        "tag": "contact_information",
        "domain": "business_info",
        "patterns": [
            # English
            "how can i contact you",
            "what's your phone number",
            "how do i reach you",
            "contact info",
            "email address",
            "phone number",
            "contact details",
            "how to contact",
            "reach out",
            
            # Swahili
            "niweze kuwasiliana vipi",
            "nambari yenu ya simu",
            "niweze kuwafikia vipi",
            "taarifa za mawasiliano",
            "barua pepe yenu",
            "namba ya simu",
            "email yenu",
            "nitawasiliana aje",
            
            # French
            "comment vous contacter",
            "quel est votre numéro",
            "comment vous joindre",
            "informations de contact",
            "adresse email",
            "numéro de téléphone",
            
            # Spanish
            "cómo contactarlos",
            "cuál es su número",
            "cómo comunicarme",
            "información de contacto",
            "correo electrónico",
            "número de teléfono",
            
            # Arabic
            "كيف أتصل بكم",
            "ما هو رقمكم",
            "معلومات الاتصال",
            "البريد الإلكتروني",
            "رقم الهاتف"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-005",
        "requires_rag": True
    },

    {
        "tag": "payment_methods",
        "domain": "business_info",
        "patterns": [
            # English
            "what payment methods do you accept",
            "do you take credit cards",
            "can i pay with mpesa",
            "payment options",
            "how can i pay",
            "do you accept cash",
            "accepted payments",
            "payment types",
            
            # Swahili
            "mnakubali malipo gani",
            "mnakubali kadi",
            "naweza kulipa kwa mpesa",
            "njia za malipo",
            "naweza kulipa vipi",
            "mnakubali cash",
            "malipo ya nini",
            "payment methods",
            
            # French
            "quels moyens de paiement acceptez-vous",
            "acceptez-vous les cartes",
            "puis-je payer par carte",
            "options de paiement",
            "comment payer",
            "acceptez-vous espèces",
            
            # Spanish
            "qué métodos de pago aceptan",
            "aceptan tarjetas",
            "puedo pagar con tarjeta",
            "opciones de pago",
            "cómo puedo pagar",
            "aceptan efectivo",
            
            # Arabic
            "ما هي طرق الدفع",
            "هل تقبلون البطاقات",
            "الدفع بالبطاقة",
            "خيارات الدفع",
            "كيف أدفع",
            "تقبلون نقدا"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-006",
        "requires_rag": True
    },

    {
        "tag": "pricing_inquiry",
        "domain": "business_info",
        "patterns": [
            # English
            "how much does it cost",
            "what are your prices",
            "can you give me a quote",
            "pricing information",
            "how much do you charge",
            "cost",
            "price range",
            "what's the price",
            "how expensive",
            
            # Swahili
            "bei gani",
            "ni bei gani",
            "bei yenu",
            "ghali kiasi gani",
            "inagharimu kiasi gani",
            "bei ya nini",
            "bei",
            "ni bei ngapi",
            "inauzwa bei gani",
            "ni pesa ngapi",
            "rate gani",
            
            # French
            "combien ça coûte",
            "quels sont vos prix",
            "pouvez-vous me donner un devis",
            "informations sur les prix",
            "quel est le prix",
            "coût",
            "tarifs",
            
            # Spanish
            "cuánto cuesta",
            "cuáles son sus precios",
            "puede darme un presupuesto",
            "información de precios",
            "cuánto cobran",
            "costo",
            "precio",
            
            # Arabic
            "كم السعر",
            "ما هي أسعاركم",
            "كم التكلفة",
            "معلومات الأسعار",
            "السعر"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-007",
        "requires_rag": True,
        "requires_handoff": True
    },

    {
        "tag": "discounts",
        "domain": "sales",
        "patterns": [
            # English
            "do you have any discounts",
            "are there any promotions",
            "do you offer deals",
            "any special offers",
            "discount codes",
            "promo codes",
            "sales",
            "offers",
            
            # Swahili
            "mna punguzo",
            "kuna ofa",
            "mnatoa discounts",
            "kuna promotion",
            "punguzo la bei",
            "ofa gani",
            "mauzo",
            
            # French
            "avez-vous des réductions",
            "promotions disponibles",
            "offres spéciales",
            "codes promo",
            "soldes",
            
            # Spanish
            "tienen descuentos",
            "hay promociones",
            "ofertas especiales",
            "códigos de descuento",
            "rebajas",
            
            # Arabic
            "هل لديكم خصومات",
            "عروض ترويجية",
            "عروض خاصة",
            "أكواد خصم"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-008",
        "requires_rag": True
    },

    {
        "tag": "cancellation_policy",
        "domain": "policies",
        "patterns": [
            # English
            "what's your cancellation policy",
            "can i cancel my appointment",
            "do you charge for cancellations",
            "cancellation fee",
            "how do i cancel",
            "cancel order",
            
            # Swahili
            "sera ya kufuta",
            "naweza kufuta appointment",
            "mnachaji kwa kufuta",
            "ada ya kufuta",
            "ninafuta vipi",
            
            # French
            "politique d'annulation",
            "puis-je annuler",
            "frais d'annulation",
            "comment annuler",
            
            # Spanish
            "política de cancelación",
            "puedo cancelar",
            "cargo por cancelación",
            "cómo cancelo",
            
            # Arabic
            "سياسة الإلغاء",
            "هل يمكنني الإلغاء",
            "رسوم الإلغاء",
            "كيف ألغي"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-009",
        "requires_rag": True
    },

    {
        "tag": "refund_policy",
        "domain": "policies",
        "patterns": [
            # English
            "what's your return policy",
            "can i get a refund",
            "how do i return something",
            "refund policy",
            "exchange policy",
            "money back guarantee",
            "return item",
            
            # Swahili
            "sera ya kurudisha",
            "naweza kupata refund",
            "narudisha vipi",
            "sera ya refund",
            "kubadilisha bidhaa",
            "pesa back",
            
            # French
            "politique de retour",
            "puis-je être remboursé",
            "comment retourner",
            "politique de remboursement",
            "échange",
            
            # Spanish
            "política de devolución",
            "puedo obtener reembolso",
            "cómo devolver",
            "política de reembolso",
            "cambio",
            
            # Arabic
            "سياسة الإرجاع",
            "هل يمكنني استرداد المال",
            "كيف أرجع",
            "سياسة الاسترداد"
        ],
        "response_type": "faq",
        "faq_id": "FAQ-010",
        "requires_rag": True
    },

    
    # PRODUCT/SERVICE INQUIRY INTENTS
    

    {
        "tag": "services_inquiry",
        "domain": "services",
        "patterns": [
            # English
            "tell me about your services",
            "what services do you offer",
            "what can you do for me",
            "what do you provide",
            "services available",
            "what help can you give",
            "your offerings",
            "what do you do",
            
            # Swahili
            "mnatoa huduma gani",
            "huduma gani",
            "mnafanya nini",
            "msaada gani",
            "mnasaidia vipi",
            "huduma zenu",
            "mnatoa nini",
            "services zenu",
            "mnafanya kazi gani",
            
            # French
            "quels services offrez-vous",
            "que faites-vous",
            "services disponibles",
            "que proposez-vous",
            "vos services",
            
            # Spanish
            "qué servicios ofrecen",
            "qué hacen",
            "servicios disponibles",
            "qué proporcionan",
            "sus servicios",
            
            # Arabic
            "ما هي خدماتكم",
            "ماذا تقدمون",
            "الخدمات المتاحة",
            "ما الذي تفعلونه"
        ],
        "response_type": "dynamic",
        "requires_rag": True,
        "lead_capture_opportunity": True
    },

    {
        "tag": "product_inquiry",
        "domain": "products",
        "patterns": [
            # English
            "tell me about your products",
            "what products do you have",
            "what do you sell",
            "show me your products",
            "product catalog",
            "what items do you have",
            "available products",
            
            # Swahili
            "mna bidhaa gani",
            "bidhaa zenu",
            "mnauza nini",
            "nionyeshe bidhaa",
            "catalog ya bidhaa",
            "vitu gani",
            "products zenu",
            
            # French
            "quels produits avez-vous",
            "que vendez-vous",
            "montrez-moi vos produits",
            "catalogue de produits",
            "produits disponibles",
            
            # Spanish
            "qué productos tienen",
            "qué venden",
            "muéstrame sus productos",
            "catálogo de productos",
            "productos disponibles",
            
            # Arabic
            "ما هي منتجاتكم",
            "ماذا تبيعون",
            "أريني منتجاتكم",
            "كتالوج المنتجات"
        ],
        "response_type": "dynamic",
        "requires_rag": True,
        "lead_capture_opportunity": True
    },

    {
        "tag": "booking_inquiry",
        "domain": "services",
        "patterns": [
            # English
            "i want to book",
            "can i make an appointment",
            "i'd like to schedule",
            "book a service",
            "schedule an appointment",
            "reserve a slot",
            "make a reservation",
            
            # Swahili
            "nataka kubuka",
            "naweza kuweka appointment",
            "nataka ku-schedule",
            "book huduma",
            "nataka appointment",
            "reserve slot",
            
            # French
            "je veux réserver",
            "puis-je prendre rendez-vous",
            "réserver un service",
            "prendre rendez-vous",
            
            # Spanish
            "quiero reservar",
            "puedo hacer una cita",
            "reservar un servicio",
            "hacer una cita",
            
            # Arabic
            "أريد الحجز",
            "هل يمكنني حجز موعد",
            "حجز خدمة",
            "حجز موعد"
        ],
        "response_type": "direct",
        "requires_handoff": True,
        "priority": "high",
        "slots": [
            {
                "name": "user_name",
                "type": "string",
                "required": True,
                "question": "May I have your name?"
            },
            {
                "name": "service_interest",
                "type": "string",
                "required": False,
                "question": "What service are you interested in?"
            },
            {
                "name": "contact",
                "type": "string",
                "required": True,
                "question": "What's the best way to reach you?"
            }
        ]
    },

    
    # UNCLEAR/FALLBACK INTENTS
    

    {
        "tag": "unclear_input",
        "domain": "system",
        "patterns": [
            # English
            "huh", "what", "i don't understand", "unclear", "confusing",
            
            # Swahili
            "nini", "sielewi", "sifahamu",
            
            # French
            "hein", "quoi", "je ne comprends pas",
            
            # Spanish
            "qué", "no entiendo", "confuso",
            
            # Arabic
            "ماذا", "لا أفهم", "غير واضح"
        ],
        "response_type": "fallback",
        "fallback_level": 1
    },

    {
        "tag": "frustrated_user",
        "domain": "system",
        "patterns": [
            # English
            "this is bullshit", "you're not helpful", "waste of time",
            "this sucks", "useless", "terrible", "worst service", "annoying",
            
            # Swahili
            "hii ni ujinga", "hamusaidii", "mbaya sana", "useless",
            
            # French
            "c'est nul", "pas utile", "perte de temps", "terrible",
            
            # Spanish
            "esto es una mierda", "no ayuda", "pérdida de tiempo", "terrible",
            
            # Arabic
            "هذا سيء", "غير مفيد", "مضيعة للوقت"
        ],
        "response_type": "escalate",
        "priority": "high",
        "requires_handoff": True
    },

    {
        "tag": "urgent_request",
        "domain": "system",
        "patterns": [
            # English
            "emergency", "urgent", "asap", "immediately", "right now",
            "critical", "important",
            
            # Swahili
            "dharura", "haraka", "sasa hivi", "muhimu sana",
            
            # French
            "urgence", "urgent", "immédiatement", "tout de suite",
            
            # Spanish
            "emergencia", "urgente", "inmediatamente", "ahora mismo",
            
            # Arabic
            "طوارئ", "عاجل", "فورا", "الآن"
        ],
        "response_type": "escalate",
        "priority": "high",
        "requires_handoff": True
    },

    
    # META INTENTS - About the Bot
    

    {
        "tag": "bot_identity",
        "domain": "meta",
        "patterns": [
            # English
            "are you a real person", "am i talking to a robot",
            "is this automated", "are you human", "are you a bot",
            "who am i talking to",
            
            # Swahili
            "wewe ni mtu", "ni robot", "ni automated",
            "wewe ni binadamu", "ni bot",
            
            # French
            "êtes-vous une vraie personne", "suis-je en train de parler à un robot",
            "êtes-vous humain", "êtes-vous un bot",
            
            # Spanish
            "eres una persona real", "estoy hablando con un robot",
            "eres humano", "eres un bot",
            
            # Arabic
            "هل أنت شخص حقيقي", "هل أتحدث مع روبوت",
            "هل أنت إنسان", "هل أنت بوت"
        ],
        "response_type": "static",
        "response": "I'm an AI assistant here to help you 24/7! I can answer common questions and connect you with our team for more complex matters. How can I help you today?"
    },

    {
        "tag": "bot_capabilities",
        "domain": "meta",
        "patterns": [
            # English
            "what can you help me with", "what can you do",
            "can you help me with", "what are you capable of",
            
            # Swahili
            "unaweza kunisaidia na nini", "unaweza nini",
            "unaweza kusaidia na", "capabilities zako",
            
            # French
            "que pouvez-vous faire", "avec quoi pouvez-vous m'aider",
            "quelles sont vos capacités",
            
            # Spanish
            "con qué puedes ayudarme", "qué puedes hacer",
            "cuáles son tus capacidades",
            
            # Arabic
            "ماذا يمكنك أن تفعل", "بماذا يمكنك مساعدتي",
            "ما هي قدراتك"
        ],
        "response_type": "static",
        "response": "I can help you with:\n• Answering questions about our business\n• Providing information about products/services\n• Connecting you with our team\n• Taking down your information for follow-up\n\nWhat would you like help with?"
    },

    {
        "tag": "technical_issue",
        "domain": "meta",
        "patterns": [
            # English
            "the chat isn't working", "i'm having problems",
            "this isn't responding correctly", "technical issue",
            "not working",
            
            # Swahili
            "chat haifanyi kazi", "nina shida",
            "haifanyi kazi vizuri", "tatizo la kiufundi",
            
            # French
            "le chat ne fonctionne pas", "j'ai des problèmes",
            "problème technique",
            
            # Spanish
            "el chat no funciona", "tengo problemas",
            "problema técnico",
            
            # Arabic
            "الدردشة لا تعمل", "لدي مشاكل",
            "مشكلة تقنية"
        ],
        "response_type": "static",
        "response": "I apologize for the trouble! If you're experiencing technical issues, please try refreshing the page. You can also contact us directly at +254 700 123456 or info@technova.co.ke."
    },

    
    # ADDITIONAL BUSINESS INTENTS
    

    {
        "tag": "company_overview",
        "domain": "business_info",
        "patterns": [
            # English
            "about technova", "who are you", "company info",
            "tell me about your company", "what does your company do",
            
            # Swahili
            "kuhusu technova", "nyinyi ni nani", "taarifa za kampuni",
            "niambie kuhusu kampuni yenu", "kampuni yenu inafanya nini",
            
            # French
            "à propos de technova", "qui êtes-vous", "info sur l'entreprise",
            "parlez-moi de votre entreprise",
            
            # Spanish
            "sobre technova", "quiénes son", "info de la empresa",
            "háblame de su empresa",
            
            # Arabic
            "عن تكنوفا", "من أنتم", "معلومات الشركة",
            "أخبرني عن شركتكم"
        ],
        "response_type": "static",
        "requires_rag": True,
        "response": "TechNova Solutions is a technology company founded in 2015, headquartered in Nairobi, Kenya, providing innovative IT products and services across East Africa."
    },

    {
        "tag": "leadership_team",
        "domain": "business_info",
        "patterns": [
            # English
            "management", "team", "who is the ceo",
            "who runs the company", "leadership",
            
            # Swahili
            "usimamizi", "timu", "ceo ni nani",
            "nani anaongoza kampuni", "viongozi",
            
            # French
            "direction", "équipe", "qui est le pdg",
            "qui dirige l'entreprise",
            
            # Spanish
            "gerencia", "equipo", "quién es el ceo",
            "quién dirige la empresa",
            
            # Arabic
            "الإدارة", "الفريق", "من هو المدير التنفيذي"
        ],
        "response_type": "static",
        "requires_rag": True,
        "response": "TechNova Solutions is led by Paul Barasa (CEO), Jane Mwangi (CTO), and David Otieno (Head of Customer Support)."
    },

    {
        "tag": "certifications",
        "domain": "trust",
        "patterns": [
            # English
            "certifications", "accreditation", "partners",
            "are you certified",
            
            # Swahili
            "vyeti", "stakabadhi", "washirika",
            "mna cheti",
            
            # French
            "certifications", "accréditation", "partenaires",
            "êtes-vous certifiés",
            
            # Spanish
            "certificaciones", "acreditación", "socios",
            "están certificados",
            
            # Arabic
            "الشهادات", "الاعتماد", "الشركاء"
        ],
        "response_type": "static",
        "requires_rag": True,
        "response": "We are ISO 9001:2015 certified and a Microsoft Certified Partner with Cisco Networking Certification."
    },

    {
        "tag": "why_choose_us",
        "domain": "trust",
        "patterns": [
            # English
            "why technova", "why choose you",
            "what makes you different", "why should i choose you",
            
            # Swahili
            "kwa nini technova", "kwa nini nichague nyinyi",
            "ni nini kinachowafanya tofauti",
            
            # French
            "pourquoi technova", "pourquoi vous choisir",
            "qu'est-ce qui vous rend différent",
            
            # Spanish
            "por qué technova", "por qué elegirlos",
            "qué los hace diferentes",
            
            # Arabic
            "لماذا تكنوفا", "لماذا أختاركم",
            "ما الذي يميزكم"
        ],
        "response_type": "static",
        "requires_rag": True,
        "response": "Our strengths include 24/7 customer support, certified technicians, fast delivery, and custom IT solutions for businesses of all sizes."
    },
       
    # SATISFACTION CHECK
    
    {
        "tag": "satisfaction_check",
        "domain": "system",
        "patterns": [
            # English
            "are you satisfied", "was that helpful", "did that help",
            "happy with the answer", "rate our service",

            # Swahili
            "umeridhika", "imekusaidia", "unapendezwa",

            # French
            "êtes-vous satisfait", "était-ce utile", "avez-vous aimé",

            # Spanish
            "está satisfecho", "fue útil", "le gustó",

            # Arabic
            "هل أنت راضٍ", "هل كان مفيداً"
        ],
        "response_type": "dynamic",
        "requires_confirmation": True,
        "slots": [
            {
                "name": "satisfaction",
                "type": "enum",
                "values": ["yes", "no"],
                "required": False
            }
        ]
    },

    
    # REPEAT PREVIOUS
    
    {
        "tag": "repeat_previous",
        "domain": "system",
        "patterns": [
            # English
            "go back", "back", "previous", "redo that",
            "change my answer", "start over", "repeat",

            # Swahili
            "rudi nyuma", "rudi", "badilisha", "anza tena",

            # French
            "retour", "précédent", "recommencer", "revenir",

            # Spanish
            "volver", "regresar", "retroceder", "empezar de nuevo",

            # Arabic
            "رجوع", "عودة", "ابدأ من جديد"
        ],
        "response_type": "dynamic"
        
    },

    
    # SKIP STEP
    
    {
        "tag": "skip_step",
        "domain": "system",
        "patterns": [
            # English
            "skip", "next", "pass", "skip this", "move on",
            "don't need that", "not now",

            # Swahili
            "ruka", "endelea", "siitaji", "baadaye",

            # French
            "passer", "suivant", "ignorer", "pas maintenant",

            # Spanish
            "saltar", "omitir", "siguiente", "ahora no",

            # Arabic
            "تخطي", "التالي", "تجاوز"
        ],
        "response_type": "dynamic"
        
    },

    
    # HELP / BOT CAPABILITIES
    
    {
        "tag": "help",
        "domain": "system",
        "patterns": [
            # English
            "help", "i need help", "what can you do",
            "how does this work", "guide me", "instructions",

            # Swahili
            "msaada", "nahitaji msaada", "unafanya nini",
            "niongoze", "maelekezo",

            # French
            "aide", "j'ai besoin d'aide", "que pouvez-vous faire",
            "comment ça marche", "guide",

            # Spanish
            "ayuda", "necesito ayuda", "qué puedes hacer",
            "cómo funciona", "guíame",

            # Arabic
            "مساعدة", "أحتاج مساعدة", "كيف يعمل هذا"
        ],
        "response_type": "static",
        "response": "I can help you with:\n• Business information (hours, location, contact)\n• Products and services\n• Pricing and policies\n• Booking appointments\n• Connecting with our team\n\nType 'go back' to undo, 'skip' to skip optional steps, or just ask me anything!"
    },

    
    # LANGUAGE SELECTION (Explicit)
    
    {
        "tag": "language_selection",
        "domain": "system",
        "patterns": [
            # English
            "speak english", "in english", "english please",
            "change language", "switch to english",

            # Swahili
            "sema kiswahili", "kwa kiswahili", "kiswahili tafadhali",
            "badilisha lugha", "niambie kwa kiswahili",

            # French
            "en français", "parlez français", "français s'il vous plaît",
            "changer la langue",

            # Spanish
            "en español", "habla español", "español por favor",
            "cambiar idioma",

            # Arabic
            "بالعربي", "تحدث عربي", "عربي من فضلك",
            "تغيير اللغة"
        ],
        "response_type": "dynamic"
       
    },

    
    # COMPLAINT
    
    {
        "tag": "complaint",
        "domain": "support",
        "patterns": [
            # English
            "i want to complain", "i have a complaint",
            "this is not right", "i'm unhappy", "disappointed",
            "poor service", "bad experience",

            # Swahili
            "nataka kulalamika", "nina malalamiko",
            "hii si sawa", "siko furaha", "huduma mbaya",

            # French
            "je veux me plaindre", "j'ai une plainte",
            "ce n'est pas correct", "je suis mécontent",

            # Spanish
            "quiero quejarme", "tengo una queja",
            "esto no está bien", "estoy insatisfecho",

            # Arabic
            "أريد أن أشتكي", "لدي شكوى", "هذا غير صحيح"
        ],
        "response_type": "direct",
        "requires_handoff": True,
        "priority": "high",
        "slots": [
            {
                "name": "issue_type",
                "type": "string",
                "required": False,
                "question": "What is the nature of your complaint?"
            },
            {
                "name": "user_name",
                "type": "string",
                "required": True,
                "question": "May I have your name?"
            },
            {
                "name": "contact",
                "type": "string",
                "required": True,
                "question": "What's the best way to reach you?"
            }
        ]
    },

    
    # TECHNICAL SUPPORT
    
    {
        "tag": "technical_support",
        "domain": "support",
        "patterns": [
            # English
            "technical problem", "not working", "broken",
            "device issue", "laptop problem", "repair",
            "technical help", "fix my device",

            # Swahili
            "tatizo la kiufundi", "haifanyi kazi", "imevunjika",
            "shida ya laptop", "matengenezo", "nirekebishe",

            # French
            "problème technique", "ne fonctionne pas", "cassé",
            "réparation", "aide technique",

            # Spanish
            "problema técnico", "no funciona", "roto",
            "reparación", "ayuda técnica",

            # Arabic
            "مشكلة تقنية", "لا يعمل", "مكسور", "إصلاح"
        ],
        "response_type": "direct",
        "requires_handoff": True,
        "priority": "high",
        "slots": [
            {
                "name": "issue_type",
                "type": "string",
                "required": True,
                "question": "What device or system is having issues?"
            },
            {
                "name": "user_name",
                "type": "string",
                "required": True,
                "question": "May I have your name?"
            },
            {
                "name": "contact",
                "type": "string",
                "required": True,
                "question": "What's the best way to reach you?"
            }
        ]
    }
]


# Slot definitions for intents that require structured data collection
INTENT_SLOTS = {
    "greeting": ["time_of_day", "user_name", "politeness"],
    "human_handoff": ["urgency", "topic", "user_name", "contact"],
    "booking_inquiry": ["user_name", "service_interest", "contact"],
    "services_inquiry": [],
    "product_inquiry": [],
    "business_hours": [],
    "location": [],
    "contact_information": [],
    "payment_methods": [],
    "pricing_inquiry": [],
    "discounts": [],
    "cancellation_policy": [],
    "refund_policy": [],
    "satisfaction_check": ["satisfaction"],
    "complaint": ["issue_type", "user_name", "contact"],
    "technical_support": ["issue_type", "user_name", "contact"],
    "help": [],
    "language_selection": [],
    "repeat_previous": [],
    "skip_step": [],
}