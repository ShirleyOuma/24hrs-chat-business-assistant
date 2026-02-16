"""
Workflow Executor
=================

This module contains the WorkflowExecutor, a deterministic execution engine
responsible for driving multi-step conversational workflows.

Design Principles
-----------------
- Deterministic execution only
- No intent detection
- No LLM calls
- No business logic
- No persistence
- Fully auditable via SessionState mutations

The executor operates strictly on *already-decided* actions produced earlier
in the pipeline.

Pipeline Position
-----------------
       User
        ↓
     WebSocket
        ↓
    SessionStateManager
        ↓
    ConversationGuard
        ↓
    EventRouter → BUSINESS 
        ↓
    IntentDetector
        ↓
    BusinessHandlersRegistry.get()
        ↓
    BusinessIntentHandler.handle()
        ↓
    DomainResult
        ↓
    ┌──────────────────────────────────────────────────────────┐ 
    │     WorkflowExecutor (slots / confirmation / steps)      │ → HERE  
    └──────────────────────────────────────────────────────────┘
        ↓
    ResponseBuilder
        ↓
    WebSocket.send()
"""

from typing import Optional
from datetime import datetime, timezone

from app.domains.event_bus.schemas import SessionState
from app.domains.bot_engine.intents_engine.conversation_guard import ConversationGuard, GuardDecision
from app.domains.bot_engine.slots import SlotFlowEngine
from app.domains.bot_engine.intents_engine.system.registry import SystemIntentRegistry

class WorkflowExecutor:
    """
    Enterprise Workflow Executor
    ============================

    The WorkflowExecutor is responsible for **executing already-decided actions**
    in a safe, deterministic, and auditable way.

    ❗ IMPORTANT DESIGN RULE:
    -------------------------
    This class NEVER:
        - Detects intent
        - Calls LLMs
        - Makes guesses
        - Applies business logic
        - Persists data directly

    It ONLY executes decisions that were made earlier in the pipeline.

    
    
    Pipeline Position
    -----------------
            User Input
                ↓
            EventRouter
                ↓
         ConversationGuard
                ↓
      ┌────────────────────┐
      │  WorkflowExecutor  │  ← THIS CLASS
      └────────────────────┘
                ↓
    System / Business Executors




    Core Responsibilities
    ---------------------
    1. Enforce ConversationGuard decisions
    2. Handle confirmation flows (yes / no)
    3. Collect workflow slots one at a time
    4. Complete workflows deterministically
    5. Escalate safely when required
    6. Update SessionState as the single source of truth

    Architectural Guarantees
    ------------------------
    ✔ Deterministic
    ✔ Stateless (except SessionState mutation)
    """

    def __init__(
        self,
        slot_engine: SlotFlowEngine,
        guard: ConversationGuard,
        emit_workflow_result: Optional[Callable] = None
    ):
        """
        Initialize the WorkflowExecutor.

        Parameters
        ----------
        slot_engine : SlotFlowEngine
            Responsible for extracting and prompting slot values.

        guard : ConversationGuard
            Enforces safety rules such as repetition, abuse,
            infinite loops, and escalation conditions.
        """
        self.slot_engine = slot_engine
        self.guard = guard

        # Registry of system-level intents (used indirectly)
        self.system_registry = SystemIntentRegistry()
        self.emit_workflow_result = emit_workflow_result

    # ------------------------------------------------------------------
    # PUBLIC API
    # ------------------------------------------------------------------

    async def execute(
        self,
        user_input: str,
        session_state: SessionState,
        client_id: str,
        websocket,
        _emit_workflow_result: Optional[Any]
    ):
        """
        Execute one workflow step safely.

        This is the **single entry point** for workflow execution.

        Parameters
        ----------
        user_input : str
            Raw user message (already routed and guarded upstream).

        session_state : SessionState
            Mutable session object.
            Acts as the **single source of truth**.

        client_id : str
            Client identifier (used for websocket routing and analytics).

        websocket :
            Active websocket connection used to send messages.

        Execution Order (VERY IMPORTANT)
        --------------------------------
        1️⃣ ConversationGuard (safety first)
        2️⃣ Confirmation handling
        3️⃣ Slot collection
        4️⃣ Workflow completion
        """

        # --------------------------------------------------
        # 1️⃣ CONVERSATION GUARD
        # --------------------------------------------------
        # The guard ALWAYS runs first.
        # If it blocks execution, nothing else happens.
        decision = self.guard.evaluate(user_input, session_state)

        if decision == GuardDecision.WARN:
            # Non-blocking warning (execution stops)
            await websocket.send(
                client_id,
                "⚠️ I noticed we might be repeating ourselves. Let’s move forward 🙂"
            )
            return

        if decision == GuardDecision.INTERRUPT:
            # Hard reset of workflow state
            await self._reset_workflow(session_state, websocket, client_id)
            return

        if decision == GuardDecision.ESCALATE:
            # Escalate to a human agent
            await self._handoff(session_state, websocket, client_id)
            return

        # --------------------------------------------------
        # 2️⃣ CONFIRMATION HANDLING
        # --------------------------------------------------
        # Confirmation ALWAYS takes priority over slots.
        if session_state.awaiting_confirmation:
            await self._handle_confirmation(
                user_input=user_input,
                session_state=session_state,
                websocket=websocket,
                client_id=client_id,
            )
            return

        # --------------------------------------------------
        # 3️⃣ SLOT COLLECTION
        # --------------------------------------------------
        # Collect exactly ONE slot at a time.
        if session_state.pending_slots:
            await self._handle_slot_input(
                user_input=user_input,
                session_state=session_state,
                websocket=websocket,
                client_id=client_id,
            )
            return

        # --------------------------------------------------
        # 4️⃣ WORKFLOW COMPLETION
        # --------------------------------------------------
        # No pending slots, no confirmation → workflow is done.
    # 🔔 EMIT FINAL DOMAIN / WORKFLOW RESULT
        if self.emit_workflow_result:
            await self.emit_workflow_result(session_state)

        await self._complete_workflow(
            session_state=session_state,
            websocket=websocket,
            client_id=client_id,
        )

    # ------------------------------------------------------------------
    # INTERNAL HANDLERS
    # ------------------------------------------------------------------

    async def _handle_confirmation(
        self,
        user_input: str,
        session_state: SessionState,
        websocket,
        client_id: str,
    ):
        """
        Handle yes/no confirmation safely.

        This method is STRICT:
        - Accepts only explicit confirmations
        - Never guesses intent
        - Never auto-accepts ambiguous input
        """
        normalized = user_input.strip().lower()

        # ----------------------------
        # Positive confirmation
        # ----------------------------
        if normalized in {"yes", "y", "confirm", "ok"}:
            session_state.clear_confirmation()
            session_state.workflow_step = "confirmed"

            await websocket.send(client_id, "✅ Confirmed.")
            return

        # ----------------------------
        # Negative confirmation
        # ----------------------------
        if normalized in {"no", "n", "cancel"}:
            session_state.clear_confirmation()
            session_state.workflow_step = None
            session_state.pending_slots = []
            session_state.collected_slots = {}

            session_state.track_event(
                "confirmation_rejected",
                {"intent": session_state.last_intent},
            )

            await websocket.send(
                client_id,
                "❌ No problem. I’ve stopped that action."
            )
            return

        # ----------------------------
        # Ambiguous response
        # ----------------------------
        await websocket.send(
            client_id,
            "Please reply with **yes** or **no** to continue."
        )

    async def _handle_slot_input(
        self,
        user_input: str,
        session_state: SessionState,
        websocket,
        client_id: str,
    ):
        """
        Process slot input and ask the next slot if required.

        Rules:
        ------
        ✔ One slot at a time
        ✔ No guessing
        ✔ No validation here (handled elsewhere)
        """
        current_slot = session_state.pending_slots[0]

        # Extract value deterministically
        value = self.slot_engine.extract_single_value(
            slot_name=current_slot,
            text=user_input,
            language=session_state.language,
        )
        session_state.slot_retries[current_slot] = \
        session_state.slot_retries.get(current_slot, 0) + 1

        if session_state.slot_retries[current_slot] > 2:
            await websocket.send(
                client_id,
                "Let’s skip this for now."
            )
            session_state.pending_slots.pop(0)
            return

        # Slot extraction failed → retry
        if not value:
            await websocket.send(
                client_id,
                f"❓ I didn’t catch that. Could you provide **{current_slot}**?"
            )
            return

        # Slot extraction succeeded
        session_state.collect_slot(current_slot, value)
        session_state.track_event(
            "slot_collected",
            {"slot": current_slot, "value": value},
        )

        # Ask next slot if any remain
        if session_state.pending_slots:
            next_slot = session_state.pending_slots[0]
            question = self.slot_engine.get_slot_question(next_slot)

            await websocket.send(client_id, question)
            return

    async def _complete_workflow(
        self,
        session_state: SessionState,
        websocket,
        client_id: str,
    ):
        """
        Finalize workflow execution.

        At this point:
        - All slots are collected
        - No confirmation is pending
        - Workflow can safely terminate
        """
        session_state.workflow_step = None

        session_state.track_event(
            "workflow_completed",
            {"intent": session_state.last_intent},
        )

        await websocket.send(
            client_id,
            "🎉 Thanks! I’ve collected everything I need."
        )

    async def _reset_workflow(
        self,
        session_state: SessionState,
        websocket,
        client_id: str,
    ):
        """
        Reset workflow safely after guard interruption.

        Used when:
        - System is stuck
        - Repetition detected
        - Safety rules are violated
        """
        session_state.workflow_step = None
        session_state.pending_slots = []
        session_state.collected_slots = {}
        session_state.awaiting_confirmation = None

        session_state.track_event("workflow_reset")

        await websocket.send(
            client_id,
            "🔄 Let’s reset and start fresh. How can I help?"
        )

    async def _handoff(
        self,
        session_state: SessionState,
        websocket,
        client_id: str,
    ):
        """
        Escalate the conversation to a human agent.

        This method:
        - Updates escalation state
        - Tracks the event
        - Notifies the user
        """
        session_state.escalation_state = "requested"
        session_state.track_event("handoff_requested")

        await websocket.send(
            client_id,
            "👩‍💼 I’m connecting you to a human agent now."
        )

