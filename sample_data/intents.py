
INTENTS = [
    {
      "tag": "greeting",
      "domain": "system",
      "patterns": [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
        "hola",
        "bonjour",
        "habari",
        "hey there",
        "what's up"
      ],
      "response_type": "llm",
      "prompt_template": "dynamic_welcome",
      "requires_rag": False,
      "requires_confirmation": True,
      "confirmation": {
        "action": "human_handoff",
        "question": "Would you like me to connect you to a human agent?"
      },
      "slots": [
        {
          "name": "default",
          "type": "string",
          "required": False,
          "question": "How may i help you today ?  "
        },
        {
          "name": "time_of_day",
          "type": "enum",
          "values": ["morning", "afternoon", "evening", "night"],
          "required": False,
          "question": "How may i help you at this time ? "
        },
        {
          "name": "language",
          "type": "string",
          "required": False
        },
        {
          "name": "user_name",
          "type": "string",
          "required": False,
          "question": "and how may i help you today ? "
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
      "patterns": ["bye", "goodbye", "see you", "thanks"],
      "response_type": "static",
      "response": "Thank you for contacting TechNova Solutions. Have a great day!"
    },
    
    {
      "tag": "confirmation_response",
      "confidence": 0.25,
      "examples": [
        "yes",
        "yeah",
        "yep",
        "sure",
        "ok",
        "okay",
        "no",
        "nope",
        "nah",
        "not really",
        "cancel",
        "maybe",
        "later",
        "i don't know",
        "what do you mean"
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
        "I want to speak to a human",
        "Can I talk to an agent?",
        "Connect me with support",
        "I need help from a person",
        "This is too complicated, I need a human"
      ],
      "response_type": "direct",  
      "requires_rag": False,
      "prompt_template": "dynamic_handoff",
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
          "question": "What is the topic or issue you want help with?"
        },
        {
          "name": "user_name",
          "type": "string",
          "required": False,
          "question": "Can I have your name to connect you with the agent?"
        }
      ]
    },


    {
      "tag": "company_overview",
      "domain": "business_info",
      "patterns": ["about technova", "who are you", "company info"],
      "response_type": "static",
      "requires_rag": False,
      "response": "TechNova Solutions is a technology company founded in 2015, headquartered in Nairobi, Kenya, providing innovative IT products and services across East Africa."
    },

    {
      "tag": "business_hours",
      "domain": "business_info",
      "patterns": ["business hours", "when are you open", "working hours"],
      "response_type": "static",
      "response": "We are open Monday to Friday from 9:00 AM to 6:00 PM, Saturday 10:00 AM to 2:00 PM, and closed on Sundays."
    },

    {
      "tag": "locations",
      "domain": "business_info",
      "patterns": ["where are you located", "branches", "office locations"],
      "response_type": "static",
      "response": "Our head office is in Nairobi, with branches in Mombasa, Kisumu, and Dar es Salaam."
    },

    {
      "tag": "contact_information",
      "domain": "business_info",
      "patterns": ["contact", "email", "phone number", "reach you"],
      "response_type": "static",
      "response": "You can contact us via email at info@technova.co.ke or call +254 700 123456."
    },

    {
      "tag": "leadership_team",
      "domain": "business_info",
      "patterns": ["management", "team", "who is the ceo"],
      "response_type": "static",
      "response": "TechNova Solutions is led by Paul Barasa (CEO), Jane Mwangi (CTO), and David Otieno (Head of Customer Support)."
    },

    {
      "tag": "list_products",
      "domain": "products",
      "patterns": ["products", "what do you sell", "devices"],
      "response_type": "static",
      "response": "We offer TechNova Laptops, Tablets, and a wide range of accessories including chargers, keyboards, mice, and laptop bags."
    },

    {
      "tag": "product_pricing",
      "domain": "products",
      "patterns": ["price", "cost", "how much"],
      "response_type": "static",
      "response": "Laptop prices range from USD 800–2000, tablets from USD 300–900, and accessories from USD 20–150."
    },

    {
      "tag": "list_services",
      "domain": "services",
      "patterns": ["services", "what services do you offer"],
      "response_type": "static",
      "response": "We offer IT Consulting, Device Repair, and 24/7 Support & Maintenance services."
    },

    {
      "tag": "service_booking",
      "domain": "services",
      "confidence": 0.45,
      "slots": [
        {
          "name": "service",
          "question": "Which service would you like?"
        },
        {
          "name": "date",
          "question": "When would you like to schedule it?"
        },
        {
          "name": "contact",
          "question": "How can we contact you?"
        }
      ],
      "completion_message": "✅ Your service request has been submitted."
    },
    
    {
      "tag": "customer_support",
      "domain": "support",
      "patterns": ["support", "help", "technical issue"],
      "response_type": "static",
      "response": "Our support team is available 24/7. Email support@technova.co.ke or call +254 700 123456."
    },

    {
      "tag": "refund_policy",
      "domain": "support",
      "patterns": ["refund", "return policy"],
      "response_type": "static",
      "response": "We offer a 30-day return or exchange policy on all products, subject to terms and conditions."
    },

    {
      "tag": "discounts",
      "domain": "sales",
      "patterns": ["discounts", "offers", "promotions"],
      "response_type": "static",
      "response": "We offer volume discounts for businesses and special seasonal promotions."
    },
    
    {
      "tag": "certifications",
      "domain": "trust",
      "patterns": ["certifications", "accreditation", "partners"],
      "response_type": "static",
      "response": "We are ISO 9001:2015 certified and a Microsoft Certified Partner with Cisco Networking Certification."
    },
    
    {
      "tag": "why_choose_us",
      "domain": "trust",
      "patterns": ["why technova", "why choose you"],
      "response_type": "static",
      "response": "Our strengths include 24/7 support, certified technicians, fast delivery, and custom IT solutions for businesses of all sizes."
    },
    
    {
      "tag": "future_plans",
      "domain": "future",
      "patterns": ["future plans", "what's next", "roadmap"],
      "response_type": "static",
      "response": "We plan to expand to Uganda and Rwanda by 2027, launch TechNova Cloud Services by 2026, and introduce an AI-powered IT support platform."
    },
    
    {
      "tag": "technical_issue",
      "domain": "support",
      "requires_handoff": True,
      "priority": "high",
      "slots": [
        {
          "name": "issue_type",
          "question": "What problem are you experiencing?"
        },
        {
          "name": "device",
          "question": "Which device are you using?"
        },
        {
          "name": "contact",
          "question": "How can we contact you?"
        }
      ]
    }


  ]


INTENT_SLOTS = {
    "greeting": [],
    "talk_to_representative": [],
    "business_faq": [],
    "language_confirmation": [],
    "business_overview": [],
    "booking": ["service", "date"],
    "pricing": ["service"],
    "complaint": ["issue"],
}