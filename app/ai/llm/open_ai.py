import os
import openai
import asyncio

# Optional: fallback OpenAI
OPENAI_URL = os.getenv("OPENAI_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Set securely in env vars

openai.api_key = OPENAI_API_KEY


class OpenAiClients:

    @staticmethod
    async def call_free_gpt(prompt: str, language: str = "en") -> str:
        """
        Calls OpenAI free-tier GPT (gpt-3.5-turbo) to avoid quota issues.
        Uses asyncio.to_thread to prevent blocking the event loop.
        """
        try:
            print(f"[AI] OpenAI Init (free tier)...")

            messages = [
                {"role": "system", "content": f"You are a helpful assistant in {language}."},
                {"role": "user", "content": prompt},
            ]

            # Run synchronous OpenAI call in a thread
            completion = await asyncio.to_thread(
                lambda: openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",  # ✅ Free-tier
                    messages=messages,
                    temperature=0.2,
                    max_tokens=300,
                )
            )

            return completion.choices[0].message.content.strip()

        except Exception as e:
            print(f"[OPEN AI CLIENTS] {e}")
            return ""


    @staticmethod
    async def call_gpt_4o_mini(prompt: str, language: str = "en") -> str:
        """
        Optional: Calls OpenAI GPT if Ollama fails
        Uses asyncio.to_thread to prevent blocking event loop
        """
        try:
            print(f"[AI] OpenAI Init...")

            messages = [
                {"role": "system", "content": f"You are a helpful assistant in {language}."},
                {"role": "user", "content": prompt},
            ]

            # Run synchronous OpenAI call in a separate thread
            completion = await asyncio.to_thread(
                lambda: openai.ChatCompletion.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    temperature=0.2,
                    max_tokens=300,
                )
            )

            return completion.choices[0].message.content.strip()

        except Exception as e:
            print(f"[OPEN AI CLIENTS] {e}")
            return ""
