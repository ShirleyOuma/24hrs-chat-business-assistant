import os
import requests
import json
import openai
import traceback

from app.ai.utils import map_message_to_domain
from app.ai.intents.prompt_builder import build_prompt as init_prompt
from app.ai.memory.ai_memory import SESSION_MEMORY
from app.domains.bot_engine.knowledge.responses.main import get_domain_response
from app.ai.llm.open_ai import OpenAiClients

# Ollama endpoint (local)
# Make sure the Ollama server is running with: ollama run llama2 --port 11434
# OLLAMA_URL =  os.getenv("OLLAMA_URL")  # or /api/completions if 404
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

# Optional: fallback OpenAI
OPENAI_URL =  os.getenv("OPENAI_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Set securely in env vars

# Define your fallback chain
FALLBACK_CHAIN = ["ollama", "openai"]

def run_llm(
    session_state,
    prompt: str,
    system_prompt: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 512,
) -> str:
    """
    Universal LLM entry point.
    Used for:
    - Translation
    - Fallback answers
    - Summarization
    - Intent clarification
    """
    
    ai = OpenAiClients()

    # 1️⃣ Build prompt with optional RAG
    prompt = init_prompt(user_text, language, rag_context)
    prompt = build_prompt(
        user_text=user_text,
        language=language,
        intent= session_state.last_intent,
        slots=session_state.collected_slots,
        rag_context=rag_context,
        memory=memory,
        slot_summary=slot_summary
    )
    print(f"[PROMPT] "+prompt)

    if not prompt:
        # Out-of-scope message
        return (
            "I'm only able to answer questions related to our business services. "
            "Please choose a menu option or talk to a representative."
        )
    # 1️⃣ Build prompt with optional RAG

    try:
        prompt = init_prompt(user_text, language, rag_context)
        print(f"[PROMPT] "+prompt)

        return _call_ollama(prompt)
        # return run_llm.call_gpt_4o_mini(prompt=prompt, language="en")

        # 3️⃣ Final fallback (rule-based)
        return domain_ai_response(user_text, language)

    except Exception as e:
        print(f"[run_llm] Error: {e}")
        return "Sorry, I couldn't process that request right now."

def run_llm_main(prompt) -> str:
    """
    Run LLM with fallback chain: Ollama -> OpenAI -> Rule-based.
    Injects RAG context if available.
    """
    # 1️⃣ Build prompt
    if not prompt:
        # Out-of-scope message
        return (
            "I'm only able to answer questions related to our business services. "
            "Please choose a menu option or talk to a representative."
        )

    # 2️⃣ Loop over fallback chain
    for provider in FALLBACK_CHAIN:
        try:
            if provider == "openai":
                return run_llm.call_gpt_4o_mini(prompt)
            elif provider == "ollama":
                return run_llm.call_gpt_4o_mini(prompt)
        except Exception as e:
            traceback.print_exc()
            print(f"[LLM Fallback] ERROR: {provider} failed: {e}")
            # continue

    # 3️⃣ Final fallback (rule-based)
    # return domain_ai_response(user_text, language)

# -----------------------------
# Internal helper functions
# -----------------------------


def _call_ollama(prompt: str, model: str = "llama2") -> str:
    """
    Calls local Ollama LLM via HTTP POST.
    """
    print("[AI] Ollama Init...")

    try:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_predict": 300,
            },
        }

        resp = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180,  # important
        )
        resp.raise_for_status()

        data = resp.json()
        print("[AI] Ollama Success")

        return data.get("response", "").strip()

    except Exception as e:
        print("[AI ERROR] Ollama", e)
        traceback.print_exc()
        return ""


def _call_openai(prompt: str, language: str = "en") -> str:
    """
    Optional: Calls OpenAI GPT if Ollama fails
    """
    print(f"[AI] OpenAI Init...")

    openai.api_key = OPENAI_API_KEY

    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": ""}
    ]

    completion = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.2,
        max_tokens=300
    )
    return completion.choices[0].message.content.strip()

BUSINESS_TOPICS = [
    "services", "pricing", "booking", "support", "policies",
    "products", "inventory", "events", "sales", "promotions"
]

def domain_ai_response(prompt, session_id: str = "default") -> str:
    """
    Rule-based domain + LLM fallback with memory.
    Lazy-import run_llm to prevent circular import.
    """
    print(f"[AI] Domain AI RESPONSE")
    AI_DOMAIN_RESPONSES = get_domain_response()
    responses = AI_DOMAIN_RESPONSES.get(prompt.language, AI_DOMAIN_RESPONSES["en"])

    # Initialize session memory
    if session_id not in SESSION_MEMORY:
        SESSION_MEMORY[session_id] = []

    SESSION_MEMORY[session_id].append(prompt.user_text)
    topic = map_message_to_domain(prompt.user_text)

    if topic == "out_of_scope":
        return (
            f"I'm not sure about that. 😅 "
            f"I can help you with {', '.join(BUSINESS_TOPICS)} or connect you to a representative."
        )

    # Build prompt
    prompt = init_prompt(prompt.user_text, prompt.language)

    if prompt:
        try:
            llm_reply = run_llm(prompt)
            if not llm_reply.strip():
                return responses["handoff"]
            return llm_reply
        except Exception:
            return responses["handoff"]

    return responses.get(topic, responses["handoff"])