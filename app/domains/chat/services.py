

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
from app.domains.chat.models import Attachment
from app.domains.analytics.services import AnalyticsManager
from app.domains.bot_engine.intent import IntentLogic, ConversationGuard
from app.domains.bot_engine.slots import SlotsLogic, slots_confirmation_logic
from app.domains.bot_engine.handoff import HandoffLogic
from app.domains.accounts.repository import AccountsRepository
from app.domains.chat.schemas import SessionState, ConversationStage
from app.domains.sessions.redis import RedisServices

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
        self.slots = SlotsLogic(db)
        self.repo = AccountsRepository(db)
        self.handoffLogic = HandoffLogic(db)
        self.slots_confirmation = slots_confirmation_logic(db=db)
        
    async def handles_reply(self, client_id: str, user_text: str, session_state: SessionState, language: str, WebSocket):
        """
        Intent priority order (important)
        
        Place confirmation above smalltalk & greeting:
        
            - confirmation_response
            - human_handoff
            - greeting
            - faq
            - fallback
        """
        try:
            intent, confidence, slots = self.intent.detect_and_prepare_intent(
                user_input=user_text,
                session_state=session_state,
                language=session_state.language
            )
            
            print(f"[DEBUG] Intent: {intent}, Confidence: {confidence}") 
            
            session_state.pending_slots = slots
            session_state.intent_slots = slots

            # ---------------------------------
            # 1️⃣ CONFIRMATION RESPONSE
            # ---------------------------------
            if intent == "confirmation_response":
                # Let intent handler manage this based on conversation stage
                response = await self.intent.handle_intent_response(
                    intent=intent,
                    confidence=confidence,
                    slots=slots,
                    user_input=user_text,
                    session_state=session_state
                )
                if response:
                    await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": response})
                    redis = RedisServices(db=self.db)
                    await redis.save_session(client_id, session_state.to_dict())
                return

            # ---------------------------------
            # 2️⃣ HUMAN HANDOFF
            # ---------------------------------
            if intent == "human_handoff":
                # Reset conversation stage ← ADD THIS
                session_state.conversation_stage = ConversationStage.GENERAL
                
                await self.handoffLogic.agent_human_handoff(
                    session_state=session_state,
                    client_id=client_id,
                    websocket=WebSocket,
                    confidence=confidence,
                )
                return  

            # ---------------------------------
            # 3️⃣ GREETING
            # ---------------------------------
            if intent == "greeting":
                # IMPORTANT: Detect language BEFORE generating response
                from sample_data.language import LanguageDetector, LANG_MAP
                
                detected_lang = LanguageDetector.detect(user_text)
                
                # On greeting, ALWAYS reset language - greetings are clear language signals
                session_state.detected_language = detected_lang
                session_state.language = detected_lang
                
                if detected_lang != "en":
                    print(f"[LANGUAGE] Switched to: {LANG_MAP.get(detected_lang, detected_lang)}")
                            
                # Reset conversation stage
                session_state.conversation_stage = ConversationStage.GENERAL
                session_state.fallback_count = 0
                
                # Conversation Guard
                guard_response = self.conversation_guard.evaluate(
                    session_state=session_state,
                    intent=intent,
                    slot_values=slots
                )

                if guard_response:
                    self.conversation_guard.update_state(
                        session_state=session_state,
                        intent=intent,
                        slot_values=slots
                    )
                    await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": guard_response})        
                    return

                # Generate greeting response in detected language
                response = self.slots.process_greetings_response(user_text, slots, detected_lang)
                await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": response})

                # Update Session
                self.conversation_guard.update_state(session_state, intent, slots)

                # Ask next slot if needed
                if session_state.pending_slots:
                    next_slot = session_state.pending_slots.pop(0)
                    session_state.current_slot = next_slot
                    question = next_slot.get("question", "Please provide a value.")
                    await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": question})

                return

            # ---------------------------------
            # 4️⃣ ALL OTHER INTENTS (FAQ, services, etc.)
            # ---------------------------------
            # Check conversation guard
            guard_response = self.conversation_guard.evaluate(
                session_state=session_state, 
                intent=intent, 
                slot_values=slots
            )

            if guard_response:
                self.conversation_guard.update_state(
                    session_state=session_state, 
                    intent=intent, 
                    slot_values=slots
                )
                await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": guard_response})
                return

            # Generate response using the intent handler
            if intent == "out_of_scope" and session_state.conversation_stage not in [
                ConversationStage.GENERAL
            ]:
                effective_intent = "out_of_scope"
            else:
                effective_intent = intent

            response = await self.intent.handle_intent_response(
                intent=effective_intent,
                confidence=confidence,
                slots=slots,
                user_input=user_text,
                session_state=session_state
            )
            
            print(f"[DEBUG] Generated response: {response}")
            
            if response:
                print(f"[DEBUG] Sending response to WebSocket")  
                await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": response})
                
                redis = RedisServices(db=self.db)
                await redis.save_session(client_id, session_state.to_dict())
                
                # Update conversation state
                self.conversation_guard.update_state(session_state, intent, slots)
            else:
                print(f"[DEBUG] No response generated, using fallback")
                # Fallback if no response generated
                fallback = "I'm not sure how to help with that. Would you like me to connect you with our team?"
                await WebSocket.send(client_id, {"type": "message", "from": "agent", "text": fallback})

        except Exception as e:
            print(f"[ERROR] handles_reply failed: {e}")
            import traceback
            traceback.print_exc()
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
                print("[LLM ERROR]", e)
                traceback.print_exc()
                response = "Sorry, I'm having trouble generating a response. Please try again later."

            return response
    
    async def save_attachment(self, ticket_id: str, client_id: str, from_role: str, filename: str, filetype: str, data: str, caption: str = None):
        attachment = Attachment(
            ticket_id=ticket_id,
            client_id=client_id,
            from_role=from_role,
            filename=filename,
            filetype=filetype,
            data=data,
            caption=caption
        )
        self.db.add(attachment)
        await self.db.commit()
        await self.db.refresh(attachment)
        return attachment

