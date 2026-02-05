# ai/prompt_builder.py
import re
from typing import Optional, List, Dict

from app.domains.bot_engine.knowledge.prompts.main import promptsData
from app.domains.bot_engine.knowledge.language.main import languageData

from typing import Optional

# -----------------------
# Slot Validators
# -----------------------
async def validate_slot_value(slot_name: str, value: str, validator: Optional[str] = None) -> bool:
    """
    Validate a single slot value.

    Args:
        slot_name (str): Name of the slot.
        value (str): User-provided value for the slot.
        validator (str, optional): Type of validation, e.g., "email", "date", "phone".

    Returns:
        bool: True if value is valid or no validator defined, False if invalid.
    """

    SYSTEM_PROMPTS = promptsData.get_system_prompts()
    PROMPT_TEMPLATES = promptsData.get_prompt_templates()

    if not validator:
        return True  # no validation needed

    validator = validator.lower()

    if validator == "email":
        # Simple email regex
        return bool(re.match(r"[^@]+@[^@]+\.[^@]+", value))

    if validator == "date":
        from datetime import datetime
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    if validator == "phone":
        # Simple phone check: digits + optional symbols
        return bool(re.match(r"^[\d\+\-\(\)\s]{7,20}$", value))

    # Add more validators here if needed
    return True  # default to True if unknown validator

async def build_prompt(
    user_text: str,
    language: str,
    intent: str,
    slots: dict | None = None,
    memory: list[str] | None = None,
    rag_context: list[str] | None = None,
    slot_summary: str | None = None
) -> str:
    """
    Build prompt for LLM using intent, memory, RAG, system instructions, and slots.

    Args:
        user_text: The user's message.
        language: Language code ('en', 'sw', etc.).
        intent: Detected intent of the user.
        slots: Dictionary of slot values (optional).
        memory: Optional conversation memory (list of previous messages).
        rag_context: Optional RAG context (list of retrieved knowledge snippets).
        slot_summary: Optional string summarizing collected slot values.

    Returns:
        str: Full prompt string for LLM.
    """
    
    print(f"[PROMPT] Building..... ")

    LANG_MAP = await languageData.get_language_map()
    SYSTEM_PROMPTS = await promptsData.get_system_prompts()
    PROMPT_TEMPLATES = await promptsData.get_prompt_templates()
    print(f"[PROMPT] LANG_MAP: ", LANG_MAP)
    print(f"[PROMPT] SYSTEM_PROMPTS: ", SYSTEM_PROMPTS)
    print(f"[PROMPT] PROMPT_TEMPLATES: ", PROMPT_TEMPLATES)
    # print(f"[PROMPT] knowledge_block: ", knowledge_block)

    system_prompt = SYSTEM_PROMPTS["en"]
    intent_template = PROMPT_TEMPLATES.get(intent, "default")

    # Memory block
    memory_block = "\n".join(f"- {m}" for m in memory) if memory else ""

    # RAG knowledge block
    knowledge_block = "\n".join(f"- {k}" for k in rag_context) if rag_context else ""
    print(f"[PROMPT] knowledge_block: ", knowledge_block)

    # Slot block (detailed)
    slot_block = ""
    if slots:
        slot_lines = []
        for k, v in slots.items():
            if isinstance(v, list):
                v = ", ".join(str(i) for i in v)
            slot_lines.append(f"{k}: {v}")
        slot_block = "Slots:\n" + "\n".join(slot_lines)

    # Slot summary block (multi-turn collected values)
    slot_summary_block = f"Collected slot values:\n{slot_summary}" if slot_summary else ""

    # Compose all parts
    prompt_parts = [
        system_prompt,
        f"User intent: {intent} (template: {intent_template})"
    ]
    if memory_block:
        prompt_parts.append(f"Conversation memory:\n{memory_block}")
    if knowledge_block:
        prompt_parts.append(f"Approved business knowledge:\n{knowledge_block}")
    if slot_block:
        prompt_parts.append(slot_block)
    if slot_summary_block:
        prompt_parts.append(slot_summary_block)

    # Rules & user question
    # prompt_parts.append(
    #     "Rules:\n"
    #     "- Answer ONLY using the approved business knowledge.\n"
    #     "- If the answer is not present, say you do not have that information.\n"
    #     "- Never guess or invent information."
    # )
    prompt_parts.append(
        "Rules:\n"
        "- full response in {LANG_MAP[language]}."
    )
    prompt_parts.append(f"User question:\n{user_text}")

    print(f"[PROMPT] Building Success. ")

    return "\n\n".join(prompt_parts)

def build_slot_prompt(
    user_text: str,
    language: str,
    intent: str,
    slots: Dict[str, str] | None = None,
    memory: List[str] | None = None,
    rag_context: List[str] | None = None
) -> str:
    """
    Build LLM prompt using intent, filled slots, memory, and optional RAG context.
    
    Args:
        user_text: User's latest message.
        language: Language code ('en', 'sw', 'fr', 'ar').
        intent: Detected intent tag.
        slots: Filled slot values, e.g., {'business_type': 'services', 'detail_level': 'detailed'}
        memory: Previous conversation lines.
        rag_context: Retrieved business knowledge (optional).
    
    Returns:
        str: Full prompt for LLM.
    """
    
    SYSTEM_PROMPTS = promptsData.get_system_prompts()
    PROMPT_TEMPLATES = promptsData.get_prompt_templates()
    
    # 1️⃣ System instructions
    system_prompt = SYSTEM_PROMPTS.get(language, SYSTEM_PROMPTS["en"])
    
    # 2️⃣ Intent template (optional)
    intent_template = PROMPT_TEMPLATES.get(intent, "default")
    
    # 3️⃣ Memory block
    memory_block = ""
    if memory:
        memory_block = "\n".join(f"- {m}" for m in memory)
    
    # 4️⃣ RAG / knowledge block
    knowledge_block = ""
    if rag_context:
        knowledge_block = "\n".join(f"- {k}" for k in rag_context)
    
    # 5️⃣ Slot summary block
    slot_block = ""
    if slots:
        slot_lines = []
        for name, value in slots:
            slot_lines.append(f"{name}: {value}")
        slot_block = "Collected Information:\n" + "\n".join(slot_lines)
    
    # 6️⃣ Compose final prompt
    prompt_parts = [
        system_prompt,
        f"User intent: {intent} (template: {intent_template})"
    ]
    
    if memory_block:
        prompt_parts.append(f"Conversation memory:\n{memory_block}")
    if knowledge_block:
        prompt_parts.append(f"Approved business knowledge:\n{knowledge_block}")
    if slot_block:
        prompt_parts.append(slot_block)
    
    # 7️⃣ Rules for LLM
    prompt_parts.append(
        "Rules:\n"
        "- Answer ONLY using the approved business knowledge and filled slots.\n"
        "- If information is missing, say you do not have that information.\n"
        "- Never guess or invent information.\n"
        "- Return swahili."
    )
    
    # 8️⃣ Include user question
    prompt_parts.append(f"User question:\n{user_text}")
    
    return "\n\n".join(prompt_parts)
