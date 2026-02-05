class GreetingResponseBuilder:
    TIME_GREETINGS = {
        "morning": "Good morning",
        "afternoon": "Good afternoon",
        "evening": "Good evening",
        "night": "Good evening"
    }

    def build(self, slot_values: dict) -> str:
        time_of_day = slot_values.get("time_of_day")
        user_name = slot_values.get("user_name")
        politeness = slot_values.get("politeness", "casual")

        greeting = self.TIME_GREETINGS.get(time_of_day, "Hello")

        if user_name:
            greeting = f"{greeting}, {user_name}"

        return greeting + (" 👋" if politeness == "casual" else ".")

class GenericLLMResponder:
    def __init__(self, llm_client, prompt_resolver):
        self.llm = llm_client
        self.prompt_resolver = prompt_resolver

    async def respond(self, user_text, intent, slot_values, context):
        prompt = self.prompt_resolver.resolve(
            intent=intent,
            slot_values=slot_values,
            context=context
        )

        return await self.llm.generate(
            system_prompt=prompt,
            user_input=user_text
        )
        
class FallbackResponseBuilder:
    def build(self) -> str:
        return "Sorry, I didn’t quite get that. Could you rephrase?"
