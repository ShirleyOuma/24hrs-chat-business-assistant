
from app.core.session_state_manager.session import SessionState

class ConfirmationLogic:
    """
    Handles yes/no confirmations in workflows.
    Updates SessionState with confirmed / needs_followup flags.
    """

    async def process_confirmation(self, user_input: str, session_state: SessionState) -> bool:
        """
        Detect if the user confirmed (yes) or rejected (no) a step.

        Args:
            user_input (str): The text entered by the user
            session_state (SessionState): Current session state

        Returns:
            bool: True if confirmed, False if not confirmed (or unclear)
        """
        text = user_input.strip().lower()
        yes_keywords = ["yes", "yep", "sure", "correct", "affirmative"]
        no_keywords = ["no", "nope", "nah", "incorrect", "negative"]

        if any(word in text for word in yes_keywords):
            session_state.confirmed = True
            session_state.needs_followup = False
            return True
        elif any(word in text for word in no_keywords):
            session_state.confirmed = False
            session_state.needs_followup = True
            return False

        # If unclear, mark as not confirmed and require follow-up
        session_state.confirmed = False
        session_state.needs_followup = True
        return False
