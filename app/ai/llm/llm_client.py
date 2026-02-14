import os
import traceback
from huggingface_hub import InferenceClient
from app.core.settings import settings


# -------------------------
# HuggingFace Client
# -------------------------
_hf_client = None

def get_hf_client() -> InferenceClient:
    """Lazy-load HuggingFace client"""
    global _hf_client
    if _hf_client is None:
        token = settings.HF_API_TOKEN
        _hf_client = InferenceClient(token=token)
    return _hf_client


# -------------------------
# Main entry point used by services.py
# -------------------------
def run_llm_main(prompt: str) -> str:
    """
    Run LLM with HuggingFace Inference API.
    Falls back to safe message if all providers fail.
    """
    if not prompt:
        return (
            "I'm only able to answer questions related to our business services. "
            "Please choose a menu option or talk to a representative."
        )

    # Try HuggingFace first
    response = _call_huggingface(prompt)
    if response:
        return response

    # Final fallback
    return (
        "I'm having trouble generating a response right now. "
        "Please try again or type 'connect me' to speak with our team."
    )


# -------------------------
# HuggingFace call
# -------------------------
def _call_huggingface(
    prompt: str,
    model: str = "mistralai/Mistral-7B-Instruct-v0.2",
    max_tokens: int = 300,
    temperature: float = 0.2,
) -> str:
    """Call HuggingFace Inference API"""
    print("[AI] HuggingFace Init...")

    try:
        client = get_hf_client()

        response = client.chat_completion(
            messages=[{"role": "user", "content": prompt}],
            model=model,
            max_tokens=max_tokens,
        )

        result = response.choices[0].message.content.strip()
        print("[AI] HuggingFace Success")
        return result

    except Exception as e:
        print(f"[AI ERROR] HuggingFace: {e}")
        traceback.print_exc()
        return ""


# -------------------------
# Legacy run_llm (kept for compatibility)
# -------------------------
def run_llm(prompt: str, **kwargs) -> str:
    """Legacy wrapper - routes to run_llm_main"""
    return run_llm_main(prompt)