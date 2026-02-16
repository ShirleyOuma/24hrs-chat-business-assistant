from .intents_engine.main import IntentLogic

from sqlalchemy.ext.asyncio import AsyncSession

# -------------------------
# CORE
# -------------------------
from app.db.sessions import get_db
from app.core.tone_engine.main import ToneEngine
from app.core.websocket.managers.client import conn_manager as ws_client
from app.core.websocket.managers.agent import conn_manager as ws_agent


# -------------------------
# DOMAIN
# -------------------------
from app.domains.analytics.services import AnalyticsManager
from app.core.session_state_manager.session import SessionState
from app.domains.bot_engine.intents_engine.conversation_guard import ConversationGuard
from app.domains.bot_engine.intents_engine.main import IntentLogic 
from app.domains.bot_engine.event_bus.router import EventRouter

class ConversationOrchestrator:
    def __init__(self, db:AsyncSession, session_state:SessionState, ws_client: ws_client, ws_agent: ws_agent):
        self.session = session_state, 
        self.ws_agent = ws_agent
        self.ws_client = ws_client
        self.db = db
        self.event_router = EventRouter()
        self.analytics_instance = AnalyticsManager(db=db)
        self.intent_logic_instance = IntentLogic(db=db)
        self.tone_engine_instance = ToneEngine(db=db, analytics=self.analytics_instance)  

    async def handleMessage(self, message: str, session_state: SessionState):
        

            try:

                event_type = self.event_router.route(user_input=message, session_state=session_state)
                print(f"[EVENT TYPE] {event_type}")

                intent =  await self.intent_logic_instance.router( 
                        user_text= message, 
                        session_state= session_state, 
                        language= session_state.language, 
                        websocket=self.ws_client
                    )

                # -------------------------
                # Conversation Guard
                # -------------------------
                await _conversationGuard.evaluate(user_input = message, session_state = self.session)

                # await _eventRouter.route(user_input)


            except RuntimeError as e:
                print(f"[WS] ERROR in router: {e}")
                raise e
        

    
