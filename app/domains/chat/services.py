

import traceback

from typing import Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession

# -------------------------
# AI Logic
# -------------------------
from app.ai.intents.prompt_builder import build_prompt
from app.ai.llm.llm_client import run_llm_main
from app.ai.intents.intents_slots import extract_slots, validate_slots
from app.ai.memory.ai_memory import SESSION_MEMORY

# -------------------------
# Domains
# -------------------------
from app.domains.analytics.services import AnalyticsManager
from app.domains.bot_engine.intent import IntentLogic, ConversationGuard
from app.domains.bot_engine.slots import SlotsLogic, slots_confirmation_logic
from app.domains.bot_engine.handoff import HandoffLogic
from app.domains.accounts.repository import AccountsRepository
from app.domains.chat.schemas import SessionState

# -------------------------
# Constants/Settings
# -------------------------
from app.core.settings import settings

class ChatService:
    def __init__(
            self, 
            db: AsyncSession, 
            analytics = Optional[AnalyticsManager]
        ):

        self.db = db
        self.analytics = analytics
        self.CONFIDENCE_FALLBACK = 0
        self.intent = IntentLogic(db)
        self.conversation_guard = ConversationGuard()
        self.repo = AccountsRepository(db)
        self.handoffLogic = HandoffLogic(db)
        self.slots = SlotsLogic(db, analytics)
        self.slots_confirmation = slots_confirmation_logic(db, analytics)
        
    async def handles_reply(self,  client_id: str, user_text: str, session_state: SessionState, language: str, WebSocket):
            """
            Intent priority order (important)

            Place confirmation above smalltalk & greeting:
            
                - confirmation_response

                - human_handoff
                
                - greeting

                - faq

                - fallback

            Args:
                client_id (str): _description_
                user_text (str): _description_
                session_state (SessionState): _description_
                language (str): _description_
                WebSocket (_type_): _description_

            Raises:
                e: _description_

            Returns:
                _type_: _description_
            """
            try:
                intent, confidence, slots = self.intent.detect_and_prepare_intent(
                    user_input=user_text,
                    session_state=session_state,
                    language=session_state.language
                )
                print(f"[WS] Intent: {intent, confidence, slots}")
                
                session_state.pending_slots=slots
                session_state.intent_slots=slots

                # if session_state.intent_slots == slots:
                if intent == "confirmation_response":
                    await self.slots_confirmation.evaluate(
                        session_state=session_state,
                        intent=intent,
                        intent_config=intent_config,
                        slot_values=slot_values,
                    )

                # ---------------------------------
                # Human handoff
                # ---------------------------------
                if intent == "human_handoff":
                    await self.handoffLogic.agent_human_handoff(
                        session_state=session_state,
                        client_id=client_id,
                        websocket=WebSocket,
                        confidence=confidence,
                    )

                # ---------------------------------
                # Greeting
                # ---------------------------------
                if intent == "greeting":
                    # Conversation Guard
                    guard_response = self.conversation_guard.evaluate(session_state=session_state, intent=intent, slot_values=slots)

                    if guard_response:
                        self.conversation_guard.update_state(session_state=session_state, intent=intent, slot_values=slots)
                        return await WebSocket.send(client_id=client_id, message=guard_response)

                    response = self.slots.process_greetings_response(user_text, slots)
                    await WebSocket.send(client_id=client_id, message=response)

                    # ---------------------------------
                    # Update Session
                    # ---------------------------------
                    self.conversation_guard.update_state(session_state, intent, slots)


                    # ---------------------------------
                    # Ask next slot if needed
                    # ---------------------------------
                    if session_state.pending_slots:
                        next_slot = session_state.pending_slots.pop(0)  # dict
                        session_state.current_slot = next_slot

                        # Access question directly
                        question = next_slot.get("question", "Please provide a value.")
                        await WebSocket.send(client_id=client_id, message=question)

                        return
                
            except Exception as e:
                print(f"[WS]ERROR: process_reply: {e}")
                raise e
            
    async def process_reply(
        self,
        user_text: str,
        language: str,
        session_id: str,
        session_state,
        slot_summary: str | None = None,
        memory: list[str] | None = None,
        rag_context: list[str] | None = None
        ) -> str:
            """
            Generate response for the user using LLM, injecting slot summary if available.

            Args:
                user_text: User message
                language: Language code
                session_id: Client/session identifier
                slot_summary: Optional string summarizing collected slot values
                memory: Optional list of previous messages
                rag_context: Optional RAG context (approved business knowledge)

            Returns:
                str: LLM-generated response
            """
            # print(f"[slot_summary] {slot_summary}")
            # print(f"[memory] {memory}")
            # print(f"[rag_context] {rag_context}")
            # print(f"[session_state.collected_slots] {session_state.collected_slots}")
            # print(f"[session_state.last_intent] {session_state.last_intent}")
            # Prepend slot summary to memory for context
            memory_block = memory.copy() if memory else []
            if slot_summary:
                memory_block.append(f"Collected slots:\n{slot_summary}")

            # # Default intent for prompt (can be enhanced to pass actual intent)
            # intent = session_state.last_intent or "general"  # fallback

            # Build the prompt
            prompt = await build_prompt(
                user_text=user_text,
                language=language,
                intent= session_state.last_intent,
                slots=session_state.collected_slots,
                rag_context=rag_context,
                memory=memory,
                slot_summary=slot_summary
            )

            # Call the LLM
            try:
                response = run_llm_main(prompt)
            except Exception as e:
                print(f"[WS]ERROR: process_reply: {e}")
                traceback.print_exc()
                response = "Sorry, I'm having trouble generating a response. Please try again later."

            return response

