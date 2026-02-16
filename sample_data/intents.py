SYSTEM_INTENTS = [
                      {
                        "tag": "greeting",
                        "purpose": "Welcome the user and initiate conversation context.",
                        "tone_control": "Resolved by ToneEngine",
                        "slots": [
                          {"name": "user_name", "type": "string", "required": False, "description": "User's name for personalization."},
                          {"name": "language", "type": "enum", "values": ["en", "es", "fr", "de", "sw", "zh"], "required": False, "description": "Preferred language."},
                          {"name": "time_of_day", "type": "enum", "values": ["morning", "afternoon", "evening", "night"], "required": False, "description": "Contextual greeting based on time."}
                        ],
                        "conditional_steps": "Optional handoff prompt if user requests human agent or fallback occurs.",
                        "enterprise_notes": "Entry point for conversation. Locks tone for brand consistency. Supports multilingual greetings."
                      },
                      {
                        "tag": "salutation",
                        "purpose": "Lightweight or casual greeting variant.",
                        "tone_control": "Uses session tone",
                        "slots": [],
                        "conditional_steps": "Triggered after greeting or in informal contexts.",
                        "enterprise_notes": "Quick UX alternative. Reuses session tone."
                      },
                      {
                        "tag": "language_selection",
                        "purpose": "Set or update user preferred language.",
                        "tone_control": "Neutral",
                        "slots": [
                          {"name": "language", "type": "enum", "values": ["en", "es", "fr", "de", "sw", "zh"], "required": True, "description": "User-selected language."}
                        ],
                        "conditional_steps": "May prompt user to confirm selection before tone enforcement.",
                        "enterprise_notes": "Supports multilingual deployment. Integrates with ToneEngine for tone adaptation."
                      },
                      {
                        "tag": "tone_resolution",
                        "purpose": "Resolve and lock conversation tone.",
                        "tone_control": "Primary owner",
                        "slots": [
                          {"name": "explicit_tone", "type": "enum", "values": ["formal", "informal", "friendly", "empathetic"], "required": False, "description": "User-selected tone."},
                          {"name": "inferred_tone", "type": "enum", "values": ["formal", "informal", "friendly", "empathetic"], "required": False, "description": "System-inferred tone."}
                        ],
                        "conditional_steps": "One-time execution to lock session tone.",
                        "enterprise_notes": "Overrides user input if business policy dictates tone. Ensures brand consistency."
                      },
                      {
                        "tag": "confirmation_response",
                        "purpose": "Yes / No / Other responses for workflows and approvals.",
                        "tone_control": "Inherits session tone",
                        "slots": [
                          {"name": "confirmation", "type": "enum", "values": ["yes", "no", "other"], "required": True, "description": "User confirmation response."}
                        ],
                        "conditional_steps": "Conditional routing for workflows, approvals, or iterative multi-step forms.",
                        "enterprise_notes": "Supports decision branching and approval flows. Triggers follow-ups if negative or unclear."
                      },
                      {
                        "tag": "repeat_previous",
                        "purpose": "Go back one step in a multi-step workflow.",
                        "tone_control": "Inherits session tone",
                        "slots": [],
                        "conditional_steps": "Step-based iteration. Returns to previous slot or workflow stage.",
                        "enterprise_notes": "Enables user to correct previous input. Useful in multi-step forms."
                      },
                      {
                        "tag": "skip_step",
                        "purpose": "Skip optional step in multi-step workflows.",
                        "tone_control": "Inherits session tone",
                        "slots": [],
                        "conditional_steps": "Step-based. Marks optional slot as skipped.",
                        "enterprise_notes": "Improves UX. Ensures workflow continues without blocking user."
                      },
                      {
                        "tag": "help",
                        "purpose": "Explain system features or provide assistance.",
                        "tone_control": "Supportive",
                        "slots": [
                          {"name": "topic", "type": "string", "required": False, "description": "Topic or area for help request."}
                        ],
                        "conditional_steps": "Optional follow-ups based on context or topic.",
                        "enterprise_notes": "Context-aware help. Can provide guidance for workflows, slots, or system usage."
                      },
                      {
                        "tag": "fallback",
                        "purpose": "Handle unrecognized or unknown inputs.",
                        "tone_control": "Neutral",
                        "slots": [],
                        "conditional_steps": "Retry user input or escalate to human handoff.",
                        "enterprise_notes": "Safe default intent. Ensures conversation never breaks."
                      },
                      {
                        "tag": "human_handoff",
                        "purpose": "Escalate conversation to a human agent.",
                        "tone_control": "Empathetic / Formal",
                        "slots": [
                          {"name": "urgency", "type": "enum", "values": ["low", "medium", "high"], "required": False, "description": "Escalation priority."},
                          {"name": "topic", "type": "string", "required": False, "description": "Subject of the escalation."},
                          {"name": "contact", "type": "string", "required": False, "description": "User contact info if required by agent."}
                        ],
                        "conditional_steps": "Triggered on fallback, low confidence, or critical intent detection.",
                        "enterprise_notes": "SLA-aware escalation. Creates tickets, sends notifications, and logs analytics."
                      },
                      {
                        "tag": "satisfaction_check",
                        "purpose": "Confirm user satisfaction post-service or workflow.",
                        "tone_control": "Dynamic override allowed",
                        "slots": [
                          {"name": "satisfaction", "type": "enum", "values": ["satisfied", "unsatisfied"], "required": True, "description": "User satisfaction status."},
                          {"name": "reason", "type": "string", "required": False, "description": "Reason for dissatisfaction."},
                          {"name": "next_action", "type": "enum", "values": ["survey", "service_followup", "human_handoff", "goodbye"], "required": False, "description": "Next action based on satisfaction."}
                        ],
                        "conditional_steps": "Iterative loop until resolution. May trigger survey, service follow-up, or handoff.",
                        "enterprise_notes": "Ensures quality control and compliance. Integral to enterprise feedback mechanisms."
                      },
                      {
                        "tag": "goodbye",
                        "purpose": "End conversation politely and brand-safe.",
                        "tone_control": "Inherits session tone",
                        "slots": [],
                        "conditional_steps": "Final message, may trigger follow-up survey or closing analytics.",
                        "enterprise_notes": "Closes conversation cleanly. Ensures consistent tone and branding."
                      }
                    ]

DATA_COLLECTION_INTENTS=[]
CONDITIONAL_AND_MULTI_STEP_INTENTS=[]
BUSINESS_DOMAIN_INTENTS=[]
BUSINESS_DOMAIN_INTENTS=[]
SUPPORT_AND_TRUST_INTENTS=[]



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