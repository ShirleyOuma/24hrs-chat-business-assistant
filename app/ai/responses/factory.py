class IntentResponseFactory:
    def __init__(
        self,
        llm_responder,
        rag_responder,
    ):
        self.llm_responder = llm_responder
        self.rag_responder = rag_responder

        # Deterministic handlers
        self.deterministic_map = {
            "greeting": GreetingResponseBuilder(),
            "farewell": FarewellResponseBuilder(),
        }

    async def build_response(
        self,
        intent: dict,
        user_text: str,
        slot_values: dict,
        context: dict | None = None
    ) -> str:
        tag = intent["tag"]
        response_type = intent.get("response_type", "llm")
        requires_rag = intent.get("requires_rag", False)

        # 1️⃣ Deterministic (NO LLM)
        if tag in self.deterministic_map:
            return self.deterministic_map[tag].build(slot_values)

        # 2️⃣ RAG-based response
        if requires_rag:
            return await self.rag_responder.respond(
                user_text=user_text,
                intent=intent,
                slot_values=slot_values,
                context=context
            )

        # 3️⃣ LLM-based response
        if response_type == "llm":
            return await self.llm_responder.respond(
                user_text=user_text,
                intent=intent,
                slot_values=slot_values,
                context=context
            )

        # 4️⃣ Hard fallback
        return FallbackResponseBuilder().build()
