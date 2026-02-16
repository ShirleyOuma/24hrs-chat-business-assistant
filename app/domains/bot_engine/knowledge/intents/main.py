from app.db.sessions import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sample_data.intents import SYSTEM_INTENTS, CONDITIONAL_AND_MULTI_STEP_INTENTS, BUSINESS_DOMAIN_INTENTS
from app.db.sessions import get_db
from typing import Optional, List, Dict

class SlotsDataServices:
    """
    Intent provider.
    Today: static Python list
    Tomorrow: DB-backed
    """
    def __init__(self, db: Optional[AsyncSession]):
        self.db = db
        # self.repo = 

    async def get_slots() -> List[Dict]:
        # Todo 🔹  Later:
        # return await self.repo._get_from_db()
        return INTENT_SLOTS




class IntentsDataServices:
    """
    Intent provider.
    Today: static Python list
    Tomorrow: DB-backed
    """
    def __init__(self, db: Optional[AsyncSession]):
        self.db = db
        # self.repo = 

    def system_intents() -> List[Dict]:
        """
        get system intents

        Raises:
            e: Exception

        Returns:
            List[Dict]: System intents as JSON-serializable list
        """
        try:

            # Todo 🔹  Later:
            # return await self.repo.get_system_intents()

            if not SYSTEM_INTENTS:
                raise AssertionError("BOT ENGINE ERROR", "KNOWLEDGE BASE", "Intents", "get intents")

            return SYSTEM_INTENTS
        
        except Exception as e:
            raise e

    def conditional_and_multi_step_intents() -> List[Dict]:
        """
        Return "conditional and multi step_intents" intents as JSON-serializable list
        """
        try:
            # Todo 🔹  Later:
            # return await self.repo.get_conditional_and_multi_step_intents()

            if not CONDITIONAL_AND_MULTI_STEP_INTENTS:
                raise AssertionError("BOT ENGINE ERROR", "KNOWLEDGE BASE", "Intents", "get intents")

            return CONDITIONAL_AND_MULTI_STEP_INTENTS
        
        except Exception as e:
            raise e

    def data_collection_intents() -> List[Dict]:
        """
        Return System intents as JSON-serializable list
        These are action-oriented intents for transactional or registration purposes
        """
        try:
            # Todo 🔹  Later:
            # return await self.repo.get_data_collection_intent()

            if not DATA_COLLECTION_INTENTS:
                raise AssertionError("BOT ENGINE ERROR", "KNOWLEDGE BASE", "Intents", "get_data_collection_intents")

            return DATA_COLLECTION_INTENTS
        
        except Exception as e:
            raise e

    def business_domain_intents() -> List[Dict]:
        """
        Get Business Domain Intents:

            •	These intents are reusable across any business domain.
            
            •	Conditional intents (confirmation_response, repeat_previous, skip_step) allow multi-step conversation 
                logic.
            
            •	Feedback can be linked to any business transaction or support flow.

        Raises:
            AssertionError: data not fount
            e: data not fount

        Returns:
            List[Dict]: _description_
        """
        try:
            # Todo 🔹  Later:
            # return await self.repo.get_data_collection_intent()

            if not BUSINESS_DOMAIN_INTENTS:
                raise AssertionError("BOT ENGINE ERROR", "KNOWLEDGE BASE", "Intents", "get_business_domain_intents")

            return DATA_COLLECTION_INTENTS
        
        except Exception as e:
            raise e

    def support_and_trust_intents() -> List[Dict]:
        """
        Return System intents as JSON-serializable list
        These cover information dissemination, FAQs, catalogues, and projects
        """
        try:

            # Todo 🔹  Later:
            # return await self.repo._get_from_db()

            if not SUPPORT_AND_TRUST_INTENTS:
                raise AssertionError("BOT ENGINE ERROR", "KNOWLEDGE BASE", "Intents", "get_support_and_trust_intents")

            return SUPPORT_AND_TRUST_INTENTS
        
        except Exception as e:
            raise e