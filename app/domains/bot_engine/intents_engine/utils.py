class BaseIntentHandler:
    """
    Base Business Intent Handler
    ============================

    All business handlers MUST:
    - return DomainResult-like dict
    - never send websocket messages directly
    - never mutate persistence
    """

    priority: str = "normal"
    allow_iteration: bool = False

    async def handle(self, user_input, session_state):
        raise NotImplementedErrors