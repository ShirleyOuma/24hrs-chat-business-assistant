# | Layer                   | Covered 
# | ----------------------- | ------- 
# | SessionStateManager     | ✅      
# | State persistence & TTL | ✅       
# | ConversationGuard       | ✅       
# | EventRouter             | ✅       
# | System Executors        | ✅       
# | Confirmation safety     | ✅       
# | Workflow slot flow      | ✅       
# | Full pipeline           | ✅       


# 🧠 PIPELINE UNDER TEST (What we’re validating)
# User Input
#    ↓
# SessionStateManager (load / persist / migrate)
#    ↓
# ConversationGuard (repeat / abuse / loop)
#    ↓
# EventRouter
#    ↓
# SystemIntentExecutor | WorkflowExecutor | BusinessLogic
#    ↓
# State Update + TTL Refresh