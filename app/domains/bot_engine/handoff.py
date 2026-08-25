import traceback
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.tickets.services import TicketService
from app.domains.analytics.services import AnalyticsManager
from app.domains.tickets.schemas import TicketCreate
from app.domains.chat.schemas import ConversationStage
from app.core.websocket.managers.agent import conn_manager as ws_agent_conn_manager

class HandoffLogic:
    def __init__(
        self, 
        db: AsyncSession, 
        analytics = AnalyticsManager, 
        ticket_services=TicketService
        ):
        self.db = db
        self.analytics = analytics
        self.ticket_services = ticket_services(db)

    # Initialize AnalyticsManager instance
    async def agent_human_handoff(
        self,
        session_state,
        client_id,
        websocket,
        confidence,
    ):
        """
        Handle human agent handoff with online/offline logic.
        Creates ticket and sends appropriate response.
        """
        try:
            is_online = self._is_business_online()
            
            if is_online:
                # ONLINE - Create ticket immediately
                print("[HANDOFF] Business online - creating ticket...")
                
                ticketPayload = TicketCreate(
                    client_id=client_id,
                    intent="human_handoff",
                    slots=session_state.collected_slots or {},
                    language=session_state.language or "en",
                    confidence=confidence or 1.0
                )

                ticket = await self.ticket_services.create_ticket(payload=ticketPayload)

                if ticket.id:
                    print(f"[HANDOFF] ✅ Ticket {ticket.id} created")
                    try:
                        await ws_agent_conn_manager.broadcast({
                            "type": "new_ticket",
                            "ticket_id": str(ticket.id),
                            "intent": ticket.intent,
                            "priority": ticket.priority,
                            "language": ticket.language,
                            "created_at": str(ticket.created_at)
                        })
                    except Exception as e:
                        print(f"[HANDOFF] Broadcast failed: {e}")
                    
                    session_state.handoff_context = {"ticket_id": str(ticket.id)}
                    session_state.last_user_input = ""
                    
                    # Multilingual success messages
                    responses = {
                        "en": "✅ Connected! An agent will join this chat shortly. Please hold on.",
                        "sw": "✅ Umeunganishwa! Agent atajiunga hivi karibuni.",
                        "fr": "✅ Connecté! Un agent va rejoindre.",
                        "es": "✅ ¡Conectado! Un agente se unirá pronto.",
                        "ar": "✅ متصل! سينضم وكيل قريباً."
                    }
                    
                    response = responses.get(session_state.language, responses["en"])
                    
                    # Send response
                    await websocket.send(client_id, message=response)
                    
                return ticket
            
            else:
                # OFFLINE - Would need lead capture (handled elsewhere)
                print("[HANDOFF] Business offline - lead capture needed")
                
                
                session_state.conversation_stage = ConversationStage.LEAD_CAPTURE_NAME
                session_state.inquiry_topic = "human_handoff_offline"
                
                offline_msg = {
                    "en": "We're currently offline. Our hours are Monday-Friday 9 AM - 6 PM. May I have your name?",
                    "sw": "Hatupo mtandaoni. Saa za kazi: Jumatatu-Ijumaa 9 AM - 6 PM. Jina lako?",
                    "fr": "Nous sommes hors ligne. Nos heures: Lundi-Vendredi 9h - 18h. Puis-je avoir votre nom?",
                    "ar": "نحن غير متصلين. ساعات العمل: الإثنين-الجمعة 9 صباحاً - 6 مساءً. هل يمكنني الحصول على اسمك؟",
                    "es": "Estamos fuera de línea. Horario: Lunes-Viernes 9 AM - 6 PM. ¿Puedo tener su nombre?"
                }
                
                response = offline_msg.get(session_state.language, offline_msg["en"])
                await websocket.send(client_id, message=response)
                
                return None
                
        except Exception as e:
            print(f"[HANDOFF] ❌ Error: {e}")
            traceback.print_exc()
            
            # Send error message
            await websocket.send(client_id, message="I'm having trouble connecting you. Please call +254 700 123456.")
            raise e
    
    def _is_business_online(self) -> bool:
        """Check if business is currently open (9 AM - 6 PM Mon-Fri)"""
        from datetime import datetime
        now = datetime.now()
        current_day = now.strftime('%A').lower()
        
        # Weekend check
        if current_day in ['saturday', 'sunday']:
            return False
        
        # Hour check (9 AM - 6 PM)
        hour = now.hour
        return 9 <= hour < 18