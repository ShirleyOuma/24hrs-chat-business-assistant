import re
import json
from datetime import datetime, timedelta
from typing import Any, List, Dict, Optional, Tuple
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.intents.intent_detector import detect_intent
from app.domains.analytics.services import AnalyticsManager
from app.domains.bot_engine.slots import SlotsLogic
from app.domains.chat.schemas import SessionState, ConversationStage
from sample_data.tone_engine import ToneEngine

from sample_data.language import (
    LanguageDetector,
    ConfirmationHandler,
    get_translation,
    LANG_MAP
)


class IntentLogic:

    def __init__(
        self,
        db: AsyncSession,
        analytics: AnalyticsManager = AnalyticsManager,
        repeat_window_seconds: int = 15,
        max_repeats: int = 2,
    ):
        self.db = db
        self.analytics = analytics
        self.slots = SlotsLogic(db)
        self.max_repeats = max_repeats
        self.repeat_window_seconds = 15
        self.business_data = self._load_business_data()

    def _load_business_data(self):
        """Load business knowledge from JSON file."""
        try:
            base_path = Path(__file__).parent / "knowledge" / "base.json"
            with open(base_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("business", {})
        except Exception as e:
            print(f"[ERROR] Failed to load business data: {e}")
            return {}

    # -------------------------------------------------
    # Intent detection
    # -------------------------------------------------
    def detect_and_prepare_intent(self, user_input, session_state, language):
        try:
            intent, confidence, slots = detect_intent(user_input)

            session_state.last_intent = intent
            session_state.intent_slots = {s["name"]: s for s in slots} if slots else {}
            session_state.collected_slots = {}

            if slots:
                detected = self.slots.extract_slots_from_text(
                    user_input,
                    list(session_state.intent_slots.keys()),
                    language=language,
                )
                session_state.collected_slots.update(
                    {k: v for k, v in detected.items() if v}
                )
                session_state.pending_slots = [
                    s for s in session_state.intent_slots
                    if s not in session_state.collected_slots
                ]

            return intent, confidence, slots

        except Exception as e:
            raise e

    async def handle_intent_response(
        self,
        intent: str,
        confidence: float,
        slots: List[Dict],
        user_input: str,
        session_state: SessionState,
    ) -> str:
        """
        Generate response based on detected intent AND conversation context.
        Enterprise features: tone detection, satisfaction checks, step navigation.
        """

        # ================================================================
        # 1️⃣ DETECT LANGUAGE (conservative - prefer English)
        # ================================================================
        detected_lang = session_state.detected_language or "en"

        # Lock language during multi-turn conversations
        # ALWAYS detect language (don't lock during conversations)
        new_lang = LanguageDetector.detect(user_input)
        if new_lang != detected_lang and new_lang != "en":
            detected_lang = new_lang
            print(f"[LANGUAGE] Switched to: {LANG_MAP.get(detected_lang, detected_lang)}")
        elif new_lang == "en" and len(user_input.split()) >= 5:
            detected_lang = new_lang
            print(f"[LANGUAGE] Switched to: english") 

        if detected_lang != session_state.detected_language:
            session_state.detected_language = detected_lang
            session_state.language = detected_lang
            
        # ================================================================
        # FRENCH BUSINESS HOURS OVERRIDE
        # ================================================================
        if detected_lang == "fr":
            user_lower = user_input.lower()
            if any(word in user_lower for word in ["horaires", "heures", "ouverts", "ouvert", "fermé"]):
                # Force business_hours intent for French hour-related queries
                intent = "business_hours"
                confidence = 0.95
                print(f"[FRENCH OVERRIDE] Forced intent to business_hours")

        # ================================================================
        # 2️⃣ DETECT & LOCK TONE (Enterprise Feature)
        # ================================================================
        tone = ToneEngine.resolve_tone(session_state, user_input, detected_lang)
        print(f"[TONE] {tone} | [STAGE] {session_state.conversation_stage.value} | [LANG] {detected_lang}")

        # ================================================================
        # 3️⃣ HANDLE STEP NAVIGATION (Go Back / Skip)
        # ================================================================
        user_lower = user_input.lower().strip()
        
        if detected_lang == "fr" and any(word in user_lower for word in ["horaires", "heures", "ouverts", "ouvert", "fermé"]):
            intent = "business_hours"
            confidence = 0.95
            print(f"[FRENCH OVERRIDE] Forced intent to business_hours")

        # GO BACK - Allow user to redo previous step
        go_back_triggers = [
            "go back", "back", "previous", "redo", "change",
            "rudi nyuma", "badilisha",  # Swahili
            "retour", "précédent",      # French
            "volver", "regresar"        # Spanish
        ]
        if any(trigger in user_lower for trigger in go_back_triggers):
            return self._handle_go_back(session_state, detected_lang)

        # SKIP - Skip optional steps
        skip_triggers = [
            "skip", "next", "pass", "later",
            "ruka",          # Swahili
            "passer",        # French
            "saltar", "omitir"  # Spanish
        ]
        if any(trigger in user_lower for trigger in skip_triggers): 
            return self._handle_skip(session_state, detected_lang)

        # ================================================================
        # 4️⃣ HANDLE CONTEXT-BASED RESPONSES (Multi-turn conversations)
        # ================================================================

        # SATISFACTION CHECK
        if session_state.conversation_stage == ConversationStage.SATISFACTION_CHECK:
            return self._handle_satisfaction_response(user_input, session_state, detected_lang, tone)

        # LEAD CAPTURE FLOW
        if session_state.conversation_stage == ConversationStage.LEAD_CAPTURE_NAME:
            return await self._handle_lead_capture_name(user_input, session_state, detected_lang)

        if session_state.conversation_stage == ConversationStage.LEAD_CAPTURE_CONTACT:
            return await self._handle_lead_capture_contact(user_input, session_state, detected_lang)

        if session_state.conversation_stage == ConversationStage.LEAD_CAPTURE_CONFIRM:
            return await self._handle_lead_capture_confirm(user_input, session_state, detected_lang)

        # FAQ FOLLOW-UP
        if session_state.conversation_stage == ConversationStage.FAQ_FOLLOWUP:
            # User asked a new question → reset and continue
            if intent != "out_of_scope" and confidence > 0.4:
                session_state.conversation_stage = ConversationStage.GENERAL
                session_state.fallback_count = 0
                # Fall through to handle new intent

            elif ConfirmationHandler.is_positive(user_input, detected_lang):
                session_state.conversation_stage = ConversationStage.GENERAL
                session_state.fallback_count = 0
                # Move to satisfaction check after positive FAQ response
                return self._trigger_satisfaction_check(session_state, detected_lang, tone)

            elif ConfirmationHandler.is_negative(user_input, detected_lang):
                # User said NO → escalate to human
                session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_NAME
                session_state.inquiry_topic = session_state.last_intent or "general inquiry"
                return get_translation("ask_name", detected_lang)

            else:
                return get_translation("faq_followup", detected_lang)

        # SERVICE FOLLOW-UP
        if session_state.conversation_stage == ConversationStage.SERVICE_FOLLOWUP:
            # Check if user asked a NEW question instead of yes/no
            if intent != "out_of_scope" and intent not in ["confirmation_response"] and confidence > 0.5:
                # User asked a follow-up question - reset stage and handle it
                session_state.conversation_stage = ConversationStage.GENERAL
                session_state.fallback_count = 0
                # Fall through to handle the new intent below
            elif ConfirmationHandler.is_positive(user_input, detected_lang):
                session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_NAME
                session_state.inquiry_topic = session_state.last_intent or "services inquiry"
                return get_translation("ask_name", detected_lang)
            elif ConfirmationHandler.is_negative(user_input, detected_lang):
                session_state.conversation_stage = ConversationStage.GENERAL
                return ToneEngine.get_tone_response("anything_else", tone, detected_lang)
            else:
                return get_translation("service_followup", detected_lang)

        # ================================================================
        # 5️⃣ HANDLE NEW INTENTS
        # ================================================================

        # GREETING
        if intent == "greeting":
            response = self.slots.process_greetings_response(user_input, slots, detected_lang)
            session_state.conversation_stage = ConversationStage.GENERAL
            session_state.last_intent = intent
            return response

        # GOODBYE
        if intent == "goodbye":
            session_state.conversation_stage = ConversationStage.CLOSED
            return self._handle_goodbye(session_state, detected_lang, tone)

        # HUMAN HANDOFF
        if intent == "human_handoff":
            # HandoffLogic will handle this in the chat service
            print("[INTENT] human_handoff detected - will be handled by HandoffLogic")
            return None  

                # SATISFACTION CHECK INTENT (User explicitly asks)
        if intent == "satisfaction_check":
            return self._trigger_satisfaction_check(session_state, detected_lang, tone)

        # BOOKING INQUIRY → Lead capture
        if intent == "booking_inquiry":
            session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_NAME
            session_state.inquiry_topic = "service booking"
            booking_translations = {
                "en": "I'd be happy to help you book a service! May I have your name?",
                "sw": "Nitafurahi kukusaidia kuweka appointment! Naweza kupata jina lako?",
                "fr": "Je serai ravi de vous aider à réserver! Puis-je avoir votre nom?",
                "ar": "يسعدني مساعدتك في الحجز! هل يمكنني الحصول على اسمك؟",
                "es": "¡Me encantaría ayudarte a reservar! ¿Puedo tener tu nombre?"
            }
            return booking_translations.get(detected_lang, booking_translations["en"])

        # FAQ INTENTS
        faq_response = await self._handle_faq_intent(intent, user_input, detected_lang, session_state)
        if faq_response:
            session_state.conversation_stage = ConversationStage.FAQ_FOLLOWUP
            session_state.last_intent = intent
            # Save step to history
            session_state.push_step(
                stage="faq_followup",
                question=faq_response,
                intent=intent
            )
            followup = get_translation("faq_followup", detected_lang)
            session_state.last_bot_question = followup
            return f"{faq_response}\n\n{followup}" 

        # SERVICE/PRODUCT INQUIRY
        
        if intent in ["services_inquiry", "product_inquiry"]:
            service_response = self._handle_service_inquiry(intent, detected_lang)
            session_state.conversation_stage = ConversationStage.SERVICE_FOLLOWUP
            session_state.last_intent = intent
            session_state.last_bot_question = service_response
            session_state.push_step(
                stage="service_followup",
                question=service_response,
                intent=intent
            )
            return service_response

        # Try general knowledge before fallback
        general_response = await self._handle_faq_intent(intent, user_input, detected_lang, session_state)
        if general_response:
            return general_response
            
        # FALLBACK
        return self._handle_fallback(session_state, detected_lang, tone)

    # ================================================================
    # SATISFACTION CHECK HANDLERS
    # ================================================================

    def _trigger_satisfaction_check(
        self,
        session_state: SessionState,
        language: str,
        tone: str
    ) -> str:
        """Trigger a satisfaction check"""
        session_state.conversation_stage = ConversationStage.SATISFACTION_CHECK
        session_state.last_satisfaction_check = datetime.now()
        return ToneEngine.get_tone_response("satisfaction_check", tone, language)

    def _handle_satisfaction_response(
        self,
        user_input: str,
        session_state: SessionState,
        language: str,
        tone: str
    ) -> str:
        """Handle user's satisfaction response"""
        session_state.conversation_stage = ConversationStage.GENERAL
        session_state.satisfaction_given = True

        if ConfirmationHandler.is_positive(user_input, language):
            session_state.satisfaction_score = "yes"
            # Happy path responses by tone
            responses = {
                "formal": {
                    "en": "I'm pleased to hear that. Is there anything else I may assist you with?",
                    "sw": "Nimefurahi kusikia hivyo. Je, kuna kitu kingine ninachoweza kukusaidia?",
                    "fr": "Je suis ravi de l'entendre. Y a-t-il autre chose que je puisse faire?",
                    "ar": "يسعدني سماع ذلك. هل هناك شيء آخر يمكنني مساعدتك به؟",
                    "es": "Me alegra escuchar eso. ¿Hay algo más en que pueda asistirle?"
                },
                "casual": {
                    "en": "Awesome! 🎉 Anything else I can help with?",
                    "sw": "Vizuri sana! 🎉 Kuna kingine?",
                    "fr": "Super! 🎉 Autre chose?",
                    "ar": "رائع! 🎉 شيء آخر؟",
                    "es": "¡Genial! 🎉 ¿Algo más?"
                },
                "neutral": {
                    "en": "Great! Is there anything else I can help you with?",
                    "sw": "Vizuri! Je, kuna kingine ninachoweza kukusaidia?",
                    "fr": "Super! Y a-t-il autre chose?",
                    "ar": "رائع! هل هناك شيء آخر؟",
                    "es": "¡Genial! ¿Hay algo más?"
                }
            }
            tone_responses = responses.get(tone, responses["neutral"])
            return tone_responses.get(language, tone_responses["en"])

        elif ConfirmationHandler.is_negative(user_input, language):
            session_state.satisfaction_score = "no"
            # Unhappy path - escalate
            session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_NAME
            session_state.inquiry_topic = "unsatisfied customer"

            apology_responses = {
                "formal": {
                    "en": "I sincerely apologize for the inconvenience. Allow me to connect you with our team. May I have your name?",
                    "sw": "Samahani sana kwa usumbufu. Niruhusu kukuunganisha na timu yetu. Naweza kupata jina lako?",
                    "fr": "Je m'en excuse sincèrement. Permettez-moi de vous connecter à notre équipe. Puis-je avoir votre nom?",
                    "ar": "أعتذر بشدة عن الإزعاج. دعني أوصلك بفريقنا. هل يمكنني الحصول على اسمك؟",
                    "es": "Me disculpo sinceramente. Permítame conectarle con nuestro equipo. ¿Puedo tener su nombre?"
                },
                "casual": {
                    "en": "Oh no, sorry about that! 😔 Let me get someone to help you better. What's your name?",
                    "sw": "Pole sana! 😔 Niruhusu nikusaidie vizuri zaidi. Jina lako ni nini?",
                    "fr": "Oh non, désolé! 😔 Laisse-moi trouver quelqu'un pour t'aider. Ton nom?",
                    "ar": "آسف جداً! 😔 دعني أجد شخصاً يساعدك بشكل أفضل. ما اسمك؟",
                    "es": "¡Oh no, lo siento! 😔 Déjame conseguir alguien que te ayude mejor. ¿Tu nombre?"
                },
                "neutral": {
                    "en": "I'm sorry to hear that. Let me connect you with our team. May I have your name?",
                    "sw": "Samahani kusikia hivyo. Niruhusu kukuunganisha na timu yetu. Naweza kupata jina lako?",
                    "fr": "Je suis désolé d'apprendre cela. Je vais vous connecter avec notre équipe. Votre nom?",
                    "ar": "آسف لسماع ذلك. دعني أوصلك بفريقنا. هل يمكنني الحصول على اسمك؟",
                    "es": "Lo siento mucho. Déjame conectarte con nuestro equipo. ¿Tu nombre?"
                }
            }
            tone_responses = apology_responses.get(tone, apology_responses["neutral"])
            return tone_responses.get(language, tone_responses["en"])

        # Unclear - re-ask
        return ToneEngine.get_tone_response("satisfaction_check", tone, language)

    # ================================================================
    # STEP NAVIGATION HANDLERS
    # ================================================================

    def _handle_go_back(self, session_state: SessionState, language: str) -> str:
        """Handle go back request"""
        previous_step = session_state.pop_step()

        if previous_step:
            # Restore the previous stage
            try:
                session_state.conversation_stage = ConversationStage(previous_step["stage"])
            except:
                session_state.conversation_stage = ConversationStage.GENERAL

            # Return the previous question
            go_back_responses = {
                "en": f"Sure, going back. {previous_step.get('question', 'What would you like to change?')}",
                "sw": f"Sawa, tunarudi nyuma. {previous_step.get('question', 'Ungependa kubadilisha nini?')}",
                "fr": f"Bien sûr, retour en arrière. {previous_step.get('question', 'Que souhaitez-vous changer?')}",
                "ar": f"حسناً، نرجع للخلف. {previous_step.get('question', 'ماذا تريد أن تغير؟')}",
                "es": f"Claro, volvemos atrás. {previous_step.get('question', '¿Qué deseas cambiar?')}"
            }
            return go_back_responses.get(language, go_back_responses["en"])

        # Can't go back further
        cant_go_back = {
            "en": "We're at the beginning of our conversation. How can I help you?",
            "sw": "Tuko mwanzo wa mazungumzo yetu. Ninaweza kukusaidia vipi?",
            "fr": "Nous sommes au début de notre conversation. Comment puis-je vous aider?",
            "ar": "نحن في بداية محادثتنا. كيف يمكنني مساعدتك؟",
            "es": "Estamos al principio de nuestra conversación. ¿Cómo puedo ayudarte?"
        }
        return cant_go_back.get(language, cant_go_back["en"])

    def _handle_skip(self, session_state: SessionState, language: str) -> str:
        """Handle skip request - only for optional steps"""
        stage = session_state.conversation_stage

        # Can only skip during lead capture confirm (additional notes is optional)
        if stage == ConversationStage.LEAD_CAPTURE_CONFIRM:
            return self._handle_lead_capture_confirm.__func__(
                self, "no", session_state, language
            )

        # Otherwise, skip is not applicable
        cant_skip = {
            "en": "I need this information to help you. Please provide a response.",
            "sw": "Nahitaji taarifa hii kukusaidia. Tafadhali toa jibu.",
            "fr": "J'ai besoin de cette information. Veuillez fournir une réponse.",
            "ar": "أحتاج هذه المعلومات لمساعدتك. الرجاء تقديم إجابة.",
            "es": "Necesito esta información para ayudarte. Por favor proporciona una respuesta."
        }
        return cant_skip.get(language, cant_skip["en"])

    def _handle_goodbye(
        self,
        session_state: SessionState,
        language: str,
        tone: str
    ) -> str:
        """Handle goodbye with tone awareness"""
        goodbye_responses = {
            "formal": {
                "en": "Thank you for contacting us. It was a pleasure assisting you. Have a wonderful day!",
                "sw": "Asante kwa kuwasiliana nasi. Ilikuwa furaha kukusaidia. Siku njema!",
                "fr": "Merci de nous avoir contacté. Ce fut un plaisir de vous aider. Bonne journée!",
                "ar": "شكراً للتواصل معنا. كان من دواعي سروري مساعدتك. يوم سعيد!",
                "es": "Gracias por contactarnos. Fue un placer asistirle. ¡Que tenga un buen día!"
            },
            "casual": {
                "en": "Bye! 👋 Come back anytime! Have a great one! 😊",
                "sw": "Kwaheri! 👋 Rudi wakati wowote! Siku njema! 😊",
                "fr": "Salut! 👋 Reviens quand tu veux! Bonne journée! 😊",
                "ar": "مع السلامة! 👋 عودة في أي وقت! يوم رائع! 😊",
                "es": "¡Adiós! 👋 ¡Vuelve cuando quieras! ¡Que te vaya genial! 😊"
            },
            "neutral": {
                "en": "Goodbye! Feel free to reach out anytime. Have a great day!",
                "sw": "Kwaheri! Jisikie huru kuwasiliana wakati wowote. Siku njema!",
                "fr": "Au revoir! N'hésitez pas à nous contacter. Bonne journée!",
                "ar": "مع السلامة! لا تتردد في التواصل في أي وقت. يوم سعيد!",
                "es": "¡Adiós! No dudes en contactarnos. ¡Que tengas un gran día!"
            }
        }
        tone_resp = goodbye_responses.get(tone, goodbye_responses["neutral"])
        return tone_resp.get(language, tone_resp["en"])

    # ========================
    # LEAD CAPTURE HANDLERS
    # ========================

    async def _handle_lead_capture_name(
        self,
        user_input: str,
        session_state: SessionState,
        language: str
    ) -> str:
        """Handle name capture - Step 1"""
        name = self._extract_name(user_input)

        if name:
            session_state.captured_name = name
            session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_CONTACT
            # Save step to history
            session_state.push_step(
                stage="lead_capture_name",
                question=get_translation("ask_contact", language, name=name)
            )
            return get_translation("ask_contact", language, name=name)
        else:
            if language == "sw":
                return "Sikupata jina lako. Tafadhali niambie jina lako kamili?"
            elif language == "fr":
                return "Je n'ai pas saisi votre nom. Pouvez-vous me donner votre nom complet?"
            elif language == "ar":
                return "لم أتمكن من الحصول على اسمك. هل يمكنك إخباري باسمك الكامل؟"
            elif language == "es":
                return "No capté tu nombre. ¿Puedes decirme tu nombre completo?"
            else:
                return "I didn't catch your name. Could you please tell me your full name?"

    async def _handle_lead_capture_contact(
        self,
        user_input: str,
        session_state: SessionState,
        language: str
    ) -> str:
        """Handle email/phone capture - Step 2 with enhanced validation"""

        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, user_input)

        # Phone pattern - flexible for Kenya and international
        phone_pattern = r'(\+?254|0)?\s*\d{9,10}|\d{10,13}'
        phone_match = re.search(phone_pattern, user_input)

        if email_match:
            session_state.captured_email = email_match.group(0)

        if phone_match:
            raw_phone = phone_match.group(0).strip()
            # Validate phone length
            digits_only = re.sub(r'\D', '', raw_phone)
            if 9 <= len(digits_only) <= 13:
                session_state.captured_phone = raw_phone
            else:
                phone_match = None  # Invalid length

        if session_state.captured_email or session_state.captured_phone:
            session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_CONFIRM
            topic = session_state.inquiry_topic or "your inquiry"
            session_state.push_step(
                stage="lead_capture_contact",
                question=get_translation("confirm_inquiry", language, topic=topic)
            )
            return get_translation("confirm_inquiry", language, topic=topic)

        # Validation failed - give specific feedback
        validation_errors = {
            "en": "I didn't catch a valid email or phone number. Please provide:• Email: example@domain.com• Phone: 0712345678 or +254712345678",
            "sw": "Sikupata barua pepe au nambari ya simu sahihi. Tafadhali toa:• Barua pepe: mfano@domain.com• Simu: 0712345678",
            "fr": "Je n'ai pas trouvé d'email ou numéro valide. Veuillez fournir:• Email: exemple@domaine.com• Téléphone: 0712345678",
            "ar": "لم أجد بريداً إلكترونياً أو رقم هاتف صحيح. يرجى تقديم:• البريد الإلكتروني: example@domain.com• الهاتف: 0712345678",
            "es": "No encontré un email o teléfono válido. Por favor proporciona:• Email: ejemplo@dominio.com• Teléfono: 0712345678"
        }
        return validation_errors.get(language, validation_errors["en"])

    async def _handle_lead_capture_confirm(
        self,
        user_input: str,
        session_state: SessionState,
        language: str
    ) -> str:
        """Handle final confirmation - Step 3"""
        
        # Collect additional notes
        if (ConfirmationHandler.is_negative(user_input, language) or
            any(phrase in user_input.lower() for phrase in ["that's it", "thats it", "nothing", "hapana", "no more"])):
            session_state.additional_notes = None
        else:
            session_state.additional_notes = user_input

        await self._save_lead(session_state)

        session_state.conversation_stage = ConversationStage.GENERAL

        name = session_state.captured_name or "there"
        contact = session_state.captured_email or session_state.captured_phone
        
        # CHECK IF THIS WAS AN OFFLINE HANDOFF
        if session_state.inquiry_topic == "human_handoff_offline":
            offline_confirmation = {
                "en": f"Thank you {name}! Our team will contact you at {contact} during business hours (Monday-Friday 9 AM - 6 PM). Your request has been logged.",
                "sw": f"Asante {name}! Timu yetu itawasiliana nawe kwenye {contact} wakati wa saa za kazi (Jumatatu-Ijumaa 9 AM - 6 PM). Ombi lako limerekodiwa.",
                "fr": f"Merci {name}! Notre équipe vous contactera à {contact} pendant les heures de bureau (Lundi-Vendredi 9h - 18h). Votre demande a été enregistrée.",
                "es": f"¡Gracias {name}! Nuestro equipo te contactará en {contact} durante el horario laboral (Lunes-Viernes 9 AM - 6 PM). Tu solicitud ha sido registrada.",
                "ar": f"شكراً {name}! سيتصل بك فريقنا على {contact} خلال ساعات العمل (الإثنين-الجمعة 9 AM - 6 PM). تم تسجيل طلبك."
            }
            
            # Clear lead capture data
            session_state.reset_lead_capture()
            
            return offline_confirmation.get(language, offline_confirmation["en"])
        
        # NORMAL LEAD CAPTURE FLOW
        response = get_translation("lead_confirmed", language, name=name, contact=contact)
        session_state.reset_lead_capture()
        return response

    async def _save_lead(self, session_state: SessionState):
        """Save captured lead to database"""
        from app.domains.tickets.models import Ticket

        print(f"[LEAD CAPTURED] Name: {session_state.captured_name}, Email: {session_state.captured_email}, Phone: {session_state.captured_phone}, Topic: {session_state.inquiry_topic}")

        try:
            ticket = Ticket(
                client_id=session_state.client_id,
                intent=session_state.inquiry_topic or "lead_capture",
                confidence=1.0,
                priority="normal",
                language=session_state.detected_language,
                slots={
                    "name": session_state.captured_name,
                    "email": session_state.captured_email,
                    "phone": session_state.captured_phone,
                    "notes": session_state.additional_notes,
                    "tone": session_state.detected_tone
                },
                status="open",
                last_message=f"Lead captured: {session_state.captured_name} - {session_state.inquiry_topic}"
            )

            self.db.add(ticket)
            await self.db.commit()
            await self.db.refresh(ticket)
            print(f"[LEAD SAVED] Ticket ID: {ticket.id}")

        except Exception as e:
            print(f"[ERROR] Failed to save lead: {e}")
            await self.db.rollback()

    # ================================================================
    # HELPER METHODS
    # ================================================================

    def _extract_name(self, text: str) -> Optional[str]:
        """Extract name from user input"""
        text = re.sub(
            r"(my name is|i am|i'm|this is|call me|jina langu ni|mimi ni|je m'appelle|je suis|me llamo|me llaman)",
            "", text, flags=re.IGNORECASE
        )
        text = text.strip()

        if 2 <= len(text) <= 50 and re.match(r'^[a-zA-Z\s\-]+$', text):
            return text.title()

        return None

    def _handle_service_inquiry(self, intent: str, language: str) -> str:
        """Handle service/product inquiries with proper follow-up"""
        if intent == "services_inquiry":
            services = self.business_data.get("services", [])
            if services:
                service_list = [svc.get("name", "") for svc in services[:3]]
                services_text = ", ".join(service_list)

                responses = {
                    "en": f"We offer: {services_text}. Would you like to discuss any of these further with our team?",
                    "sw": f"Tunatoa: {services_text}. Je, ungependa kujadili hizi zaidi na timu yetu?",
                    "fr": f"Nous offrons: {services_text}. Souhaitez-vous en discuter avec notre équipe?",
                    "ar": f"نقدم: {services_text}. هل تريد مناقشة أي منها مع فريقنا؟",
                    "es": f"Ofrecemos: {services_text}. ¿Le gustaría discutirlo con nuestro equipo?"
                }
                return responses.get(language, responses["en"])

            return get_translation("service_followup", language)

        # Products
        products = self.business_data.get("products", [])
        if products:
            product_list = [prod.get("name", "") for prod in products[:3]]
            products_text = ", ".join(product_list)

            responses = {
                "en": f"We carry: {products_text}. Would you like to know more about any specific product?",
                "sw": f"Tuna: {products_text}. Ungependa kujua zaidi kuhusu bidhaa gani?",
                "fr": f"Nous avons: {products_text}. Souhaitez-vous en savoir plus?",
                "ar": f"لدينا: {products_text}. هل تريد معرفة المزيد؟",
                "es": f"Tenemos: {products_text}. ¿Le gustaría saber más?"
            }
            return responses.get(language, responses["en"])

        return get_translation("service_followup", language)

    async def _handle_faq_intent(
        self,
        intent: str,
        user_input: str,
        detected_lang: str,
        session_state: SessionState
    ) -> Optional[str]:
        """Handle FAQ intents - answer directly from knowledge base, LLM only as fallback."""

        hours = self.business_data.get("business_hours", {})
        contact = self.business_data.get("contact", {})
        location = self.business_data.get("head_office_location", "Nairobi, Kenya")
        branches = self.business_data.get("branch_locations", [])
        branches_text = ", ".join(branches)

        direct_answers = {
            "business_hours": {
                "en": f"We are open Monday–Friday {hours.get('monday', '9:00 AM – 6:00 PM')}, Saturday {hours.get('saturday', '10:00 AM – 2:00 PM')}, and closed on Sundays.",
                "sw": f"Tunafungua Jumatatu–Ijumaa {hours.get('monday', '9:00 AM – 6:00 PM')}, Jumamosi {hours.get('saturday', '10:00 AM – 2:00 PM')}, na kufungwa Jumapili.",
                "fr": f"Nous sommes ouverts du lundi au vendredi {hours.get('monday', '9h00–18h00')}, samedi {hours.get('saturday', '10h00–14h00')}, fermés le dimanche.",
                "es": f"Abrimos de lunes a viernes {hours.get('monday', '9:00 AM – 6:00 PM')}, sábado {hours.get('saturday', '10:00 AM – 2:00 PM')}, cerrados los domingos.",
                "ar": f"نحن مفتوحون من الاثنين إلى الجمعة {hours.get('monday', '9:00 AM – 6:00 PM')}، السبت {hours.get('saturday', '10:00 AM – 2:00 PM')}، مغلقون الأحد.",
            },
            "holiday_hours": {
                "en": f"We are generally closed on public holidays. Regular hours: Monday–Friday {hours.get('monday', '9:00 AM – 6:00 PM')}.",
                "sw": f"Tunafungwa siku za likizo. Saa za kawaida: Jumatatu–Ijumaa {hours.get('monday', '9:00 AM – 6:00 PM')}.",
                "fr": f"Nous sommes fermés les jours fériés. Heures normales: lundi–vendredi {hours.get('monday', '9h00–18h00')}.",
                "es": f"Estamos cerrados en días festivos. Horario normal: lunes–viernes {hours.get('monday', '9:00 AM – 6:00 PM')}.",
                "ar": f"نحن مغلقون في العطل الرسمية. ساعات العمل: الاثنين–الجمعة {hours.get('monday', '9:00 AM – 6:00 PM')}.",
            },
            "after_hours": {
                "en": f"Outside business hours, email us at {contact.get('email', 'info@technova.co.ke')} and we will respond the next business day.",
                "sw": f"Nje ya saa za kazi, tuma barua pepe kwa {contact.get('email', 'info@technova.co.ke')}.",
                "fr": f"En dehors des heures ouvrables, écrivez à {contact.get('email', 'info@technova.co.ke')}.",
                "es": f"Fuera del horario, escríbenos a {contact.get('email', 'info@technova.co.ke')}.",
                "ar": f"خارج ساعات العمل، راسلنا على {contact.get('email', 'info@technova.co.ke')}.",
            },
            "location": {
                "en": f"Our head office is in {location}. We also have branches in {branches_text}.",
                "sw": f"Ofisi kuu yetu iko {location}. Tuna matawi pia katika {branches_text}.",
                "fr": f"Notre siège est à {location}. Nous avons aussi des succursales à {branches_text}.",
                "es": f"Nuestra oficina principal está en {location}. También tenemos sucursales en {branches_text}.",
                "ar": f"مكتبنا الرئيسي في {location}. لدينا فروع في {branches_text}.",
            },
            "contact_information": {
                "en": f"Call us at {contact.get('phone', '+254 700 123456')} or email {contact.get('email', 'info@technova.co.ke')}.",
                "sw": f"Piga simu {contact.get('phone', '+254 700 123456')} au tuma barua pepe {contact.get('email', 'info@technova.co.ke')}.",
                "fr": f"Appelez-nous au {contact.get('phone', '+254 700 123456')} ou écrivez à {contact.get('email', 'info@technova.co.ke')}.",
                "es": f"Llámenos al {contact.get('phone', '+254 700 123456')} o escriba a {contact.get('email', 'info@technova.co.ke')}.",
                "ar": f"اتصل بنا على {contact.get('phone', '+254 700 123456')} أو راسلنا على {contact.get('email', 'info@technova.co.ke')}.",
            },
            "payment_methods": {
                "en": "We accept Cash, Visa, Mastercard, M-Pesa, PayPal, Apple Pay and Google Pay.",
                "sw": "Tunakubali Cash, Visa, Mastercard, M-Pesa, PayPal, Apple Pay na Google Pay.",
                "fr": "Nous acceptons Espèces, Visa, Mastercard, M-Pesa, PayPal, Apple Pay et Google Pay.",
                "es": "Aceptamos Efectivo, Visa, Mastercard, M-Pesa, PayPal, Apple Pay y Google Pay.",
                "ar": "نقبل النقد، Visa، Mastercard، M-Pesa، PayPal، Apple Pay وGoogle Pay.",
            },
            "pricing_inquiry": {
                "en": "Our pricing varies by service. Basic services start at KSh 1,000. Contact us for a detailed quote.",
                "sw": "Bei inategemea huduma. Huduma za msingi zinaanzia KSh 1,000. Wasiliana nasi kwa bei halisi.",
                "fr": "Nos tarifs varient selon le service. Dès KSh 1 000. Contactez-nous pour un devis.",
                "es": "Los precios varían según el servicio. Desde KSh 1,000. Contáctenos para un presupuesto.",
                "ar": "تتفاوت الأسعار حسب الخدمة. تبدأ من 1,000 شلن. تواصل معنا للحصول على عرض.",
            },
            "discounts": {
                "en": "Yes! We offer volume discounts for businesses and seasonal promotions. Contact us to learn about current offers.",
                "sw": "Ndiyo! Tunatoa punguzo kwa biashara na promotions za kipindi. Wasiliana nasi.",
                "fr": "Oui! Nous offrons des remises volume et promotions saisonnières. Contactez-nous.",
                "es": "¡Sí! Ofrecemos descuentos por volumen y promociones estacionales. Contáctenos.",
                "ar": "نعم! نقدم خصومات للشركات وعروض موسمية. تواصل معنا.",
            },
            "cancellation_policy": {
                "en": "You can cancel appointments up to 24 hours in advance at no charge. Late cancellations may incur a fee.",
                "sw": "Unaweza kufuta miadi hadi masaa 24 kabla bila malipo. Kufuta kuchelewa kunaweza kuwa na ada.",
                "fr": "Vous pouvez annuler jusqu'à 24h à l'avance sans frais. Les annulations tardives peuvent entraîner des frais.",
                "es": "Puede cancelar hasta 24 horas antes sin costo. Las cancelaciones tardías pueden tener cargo.",
                "ar": "يمكنك الإلغاء قبل 24 ساعة مجاناً. قد يُفرض رسم على الإلغاء المتأخر.",
            },
            "refund_policy": {
                "en": "We offer a 30-day return or exchange policy on all products, subject to terms and conditions.",
                "sw": "Tunatoa sera ya kurudisha au kubadilisha bidhaa ndani ya siku 30.",
                "fr": "Nous offrons une politique de retour ou d'échange de 30 jours sur tous les produits.",
                "es": "Ofrecemos una política de devolución o cambio de 30 días en todos los productos.",
                "ar": "نقدم سياسة إرجاع أو استبدال لمدة 30 يوماً على جميع المنتجات.",
            },
            "company_overview": {
                "en": f"TechNova Solutions is a technology company founded in {self.business_data.get('founding_year', 2015)}, headquartered in {location}, serving East Africa.",
                "sw": f"TechNova Solutions ni kampuni ya teknolojia iliyoanzishwa mwaka {self.business_data.get('founding_year', 2015)}, makao makuu {location}.",
                "fr": f"TechNova Solutions est une entreprise technologique fondée en {self.business_data.get('founding_year', 2015)}, basée à {location}.",
                "es": f"TechNova Solutions es una empresa tecnológica fundada en {self.business_data.get('founding_year', 2015)}, con sede en {location}.",
                "ar": f"TechNova Solutions شركة تكنولوجيا تأسست عام {self.business_data.get('founding_year', 2015)}، مقرها {location}.",
            },
            "leadership_team": {
                "en": "TechNova is led by Paul Barasa (CEO), Jane Mwangi (CTO), and David Otieno (Head of Customer Support).",
                "sw": "TechNova inaongozwa na Paul Barasa (CEO), Jane Mwangi (CTO), na David Otieno (Mkuu wa Huduma kwa Wateja).",
                "fr": "TechNova est dirigée par Paul Barasa (PDG), Jane Mwangi (CTO) et David Otieno (Responsable Support).",
                "es": "TechNova está dirigida por Paul Barasa (CEO), Jane Mwangi (CTO) y David Otieno (Jefe de Soporte).",
                "ar": "تقود TechNova: Paul Barasa (الرئيس التنفيذي)، Jane Mwangi (مدير التقنية)، David Otieno (رئيس دعم العملاء).",
            },
            "certifications": {
                "en": "We are ISO 9001:2015 certified, a Microsoft Certified Partner, and hold Cisco Networking Certification.",
                "sw": "Tuna cheti cha ISO 9001:2015, Microsoft Certified Partner, na Cisco Networking Certification.",
                "fr": "Nous sommes certifiés ISO 9001:2015, Partenaire Microsoft Certifié et certifiés Cisco.",
                "es": "Somos certificados ISO 9001:2015, Socio Certificado de Microsoft y certificados Cisco.",
                "ar": "نحن حاصلون على ISO 9001:2015، شريك Microsoft المعتمد، وشهادة Cisco.",
            },
            "why_choose_us": {
                "en": "We offer 24/7 customer support, certified technicians, fast delivery, and custom IT solutions for all business sizes.",
                "sw": "Tunatoa msaada wa saa 24/7, mafundi wenye vyeti, utoaji wa haraka, na suluhisho la IT.",
                "fr": "Nous offrons un support 24/7, des techniciens certifiés, livraison rapide et solutions IT personnalisées.",
                "es": "Ofrecemos soporte 24/7, técnicos certificados, entrega rápida y soluciones IT personalizadas.",
                "ar": "نقدم دعماً على مدار الساعة، فنيين معتمدين، توصيل سريع وحلول تقنية مخصصة.",
            },
            "services_inquiry": {
                "en": f"We offer: IT Consulting (professional IT consulting for businesses), Device Repair (laptops, tablets, accessories), and 24/7 Support & Maintenance contracts. We also sell TechNova Laptops (USD 800–2000), Tablets (USD 300–900), and Accessories (USD 20–150).",
                "sw": f"Tunatoa: Ushauri wa IT, Matengenezo ya Vifaa, na Mikataba ya Msaada wa Saa 24/7. Pia tunauza Laptops (USD 800–2000), Tablets (USD 300–900), na Vifaa Vingine (USD 20–150).",
                "fr": f"Nous offrons: Conseil IT, R├⌐paration d'appareils, et contrats de Support 24/7. Nous vendons aussi des Laptops (USD 800–2000), Tablettes (USD 300–900) et Accessoires (USD 20–150).",
                "es": f"Ofrecemos: Consultor├¡a IT, Reparaci├│n de dispositivos y Soporte 24/7. Tambi├⌐n vendemos Laptops (USD 800–2000), Tablets (USD 300–900) y Accesorios (USD 20–150).",
                "ar": f"┘å┘é╪»┘à: ╪º╪│╪┤╪º╪▒╪⌐ ╪¬┘é┘å┘è╪⌐╪î ╪Ñ╪╡┘ä╪º╪¡ ╪º┘ä╪ú╪¼┘ç╪▓╪⌐╪î ╪╣┘é┘ê╪» ╪»╪╣┘à 24/7. ┘å╪¿┘è╪╣ ╪ú┘è╪╢╪º┘ï: ╪í╪º╪│╪¿╪º╪¬╪î ╪ú╪¬╪▒╪º╪¡╪î ┘ê╪Ñ╪╡╪º╪▒╪º╪¬.",
            },
            "product_inquiry": {
                "en": f"We carry: TechNova Laptops (high-performance, USD 800–2000), TechNova Tablets (long battery life, USD 300–900), and TechNova Accessories like chargers, keyboards and bags (USD 20–150).",
                "sw": f"Tuna: Laptops za TechNova (USD 800–2000), Tablets (USD 300–900), na Vifaa kama chargers na keyboards (USD 20–150).",
                "fr": f"Nous avons: Laptops TechNova (USD 800–2000), Tablettes (USD 300–900), Accessoires comme chargeurs et claviers (USD 20–150).",
                "es": f"Tenemos: Laptops TechNova (USD 800–2000), Tablets (USD 300–900), Accesorios como cargadores y teclados (USD 20–150).",
                "ar": f"┘ä╪»┘è┘å╪º: ╪í╪º╪│╪¿╪º╪¬ TechNova (USD 800–2000)╪î ╪ú╪¬╪▒╪º╪¡ (USD 300–900)╪î ┘ê╪Ñ╪╡╪º╪▒╪º╪¬ (USD 20–150).",
            },
        }

        # ── Step 1: Answer directly from knowledge base (no LLM needed) ──
        if intent in direct_answers:
            lang_responses = direct_answers[intent]
            answer = lang_responses.get(detected_lang) or lang_responses.get("en")
            if answer:
                print(f"[FAQ] Direct answer for '{intent}' in '{detected_lang}'")
                return answer

        # ── Step 2: LLM only for intents not covered above ──
        from app.ai.llm.llm_client import run_llm_main

        hours_ctx = self.business_data.get("business_hours", {})
        context_map = {
            "business_hours": f"Business hours: Monday-Friday {hours_ctx.get('monday', '9 AM-6 PM')}, Saturday {hours_ctx.get('saturday', '10 AM-2 PM')}, Sunday Closed.",
            "location": f"Head office: {location}. Branches: {branches_text}.",
            "contact_information": f"Phone: {contact.get('phone', '+254 700 123456')}, Email: {contact.get('email', 'info@technova.co.ke')}",
            "payment_methods": "We accept: Cash, Visa, Mastercard, M-Pesa, PayPal, Apple Pay, Google Pay.",
            "pricing_inquiry": "Pricing varies by service. Basic services start at KSh 1,000.",
            "company_overview": f"{self.business_data.get('name', 'TechNova Solutions')} - Founded {self.business_data.get('founding_year', '2015')} in {location}.",
        }
        business_context = context_map.get(intent, f"You are an AI assistant for {self.business_data.get('name', 'our business')}.")

        lang_inst = {
            "en": "Answer in professional English",
            "sw": "Jibu kwa Kiswahili cha kitaalamu",
            "fr": "Répondez en français professionnel",
            "es": "Responde en español profesional",
            "ar": "أجب باللغة العربية المهنية"
        }.get(detected_lang, "Answer in professional English")

        prompt = f"""You are a helpful AI assistant for a business.
Business Information: {business_context}
User Question: {user_input}
Instructions: {lang_inst}. Be concise (2-3 sentences). Never make up business-specific information.
Answer:"""

        try:
            print(f"[FAQ] Using LLM for '{intent}'")
            response = run_llm_main(prompt)
            if not response or len(response.strip()) < 5:
                return business_context
            return response
        except Exception as e:
            print(f"[FAQ ERROR] {e}")
            return business_context

    def _handle_fallback(
        self,
        session_state: SessionState,
        language: str = "en",
        tone: str = "neutral"
    ) -> str:
        """Handle unclear input with progressive fallbacks and tone awareness."""
        session_state.fallback_count += 1

        # Level 1 - tone-aware confusion message
        if session_state.fallback_count == 1:
            return ToneEngine.get_tone_response("fallback", tone, language)

        # Level 2 - structured options
        if session_state.fallback_count == 2:
            options = {
                "en": "I can assist you with:• General questions about our business• Information about our services• Connecting with one of our team membersWhich would be most helpful?",
                "sw": "Ninaweza kukusaidia na:• Maswali ya jumla kuhusu biashara yetu• Taarifa kuhusu huduma zetu• Kuwasiliana na timu yetuNi lipi litakuwa la msaada zaidi?",
                "fr": "Je peux vous aider avec:• Questions générales sur notre entreprise• Informations sur nos services• Vous connecter avec notre équipeQu'est-ce qui serait le plus utile?",
                "ar": "يمكنني مساعدتك في:• أسئلة عامة عن أعمالنا• معلومات عن خدماتنا• التواصل مع فريقناما الأكثر فائدة؟",
                "es": "Puedo ayudarte con:• Preguntas generales sobre nuestro negocio• Información sobre nuestros servicios• Conectarte con nuestro equipo¿Qué sería más útil?"
            }
            return options.get(language, options["en"])

        # Level 3 - Auto escalate to human
        session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_NAME
        session_state.inquiry_topic = "unclear request"
        session_state.fallback_count = 0
        return get_translation("ask_name", language)

    def _is_business_online(self) -> bool:
        """Check if business is currently open"""
        now = datetime.now()
        current_day = now.strftime('%A').lower()
        hours = self.business_data.get("business_hours", {})
        today_hours = hours.get(current_day, "")

        if "Closed" in today_hours or not today_hours:
            return False
        return True


# ================================================================
# CONVERSATION GUARD
# ================================================================

class ConversationGuard:
    def __init__(
        self,
        repeat_window_seconds: int = 5,
        max_repeats: int = 5,
    ):
        self.repeat_window_seconds = repeat_window_seconds
        self.max_repeats = max_repeats

    def is_repeat(self, session_state: SessionState, intent: str, slot_values=None) -> bool:
        now = datetime.utcnow()

        if not session_state.last_intent or not session_state.last_intent_at:
            session_state.last_intent = intent
            session_state.last_intent_at = now
            session_state.intent_repeat_count = 0
            return False

        if session_state.last_intent != intent:
            session_state.last_intent = intent
            session_state.last_intent_at = now
            session_state.intent_repeat_count = 0
            return False

        elapsed = now - session_state.last_intent_at

        if elapsed > timedelta(seconds=self.repeat_window_seconds):
            session_state.last_intent_at = now
            session_state.intent_repeat_count = 0
            return False

        session_state.intent_repeat_count += 1
        session_state.last_intent_at = now

        return session_state.intent_repeat_count >= self.max_repeats

    def update_state(self, session_state: SessionState, intent: str, slot_values: Dict[str, dict]):
        now = datetime.utcnow()
        session_state.last_intent_at = now

        if (session_state.last_intent == intent and session_state.last_slots == slot_values):
            session_state.repeat_count += 1
        else:
            session_state.repeat_count = 0

        session_state.last_intent = intent
        session_state.last_slots = slot_values
        session_state.last_intent_at = now

    def evaluate(self, session_state: SessionState, intent: str, slot_values: Dict[str, dict]) -> Optional[str]:
        if not self.is_repeat(session_state, intent, slot_values):
            return None

        count = session_state.repeat_count

        if count == 0:
            return None
        if count == 1:
            return "Hey again 👋 How can I help?"
        if count == 2:
            return "I'm here 🙂 What would you like to do?"
        if count >= self.max_repeats:
            session_state.awaiting_handoff_confirmation = True
            return "Would you like me to connect you to a human agent?"