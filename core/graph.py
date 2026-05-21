from langgraph.graph import StateGraph, END

# Import nodes from your existing nodes directory
from nodes.Logger_Updater import logger_updater_node
from nodes.Drafter_Node import drafter_node
from nodes.scanner_node import scanner_node
from nodes.Sender_Node import sender_node

# Import state and conditions from the core module
from core.state import AgentState
from core.conditions.retry import retry_logic

def create_graph():
    """
    Factory function to construct, wire, and compile the SDR LangGraph workflow.
    """
    # 1. Initialize the State Graph
    workflow = StateGraph(AgentState)

    # 2. Add structural nodes
    workflow.add_node("scanner", scanner_node)
    workflow.add_node("drafter", drafter_node)
    workflow.add_node("sender", sender_node)
    workflow.add_node("logger", logger_updater_node)

    # 3. Establish Entrypoint
    workflow.set_entry_point("scanner") 

    # 4. Define Direct Transitions
    workflow.add_edge("scanner", "drafter")
    workflow.add_edge("drafter", "sender")

    # 5. Define Conditional Routing for Retries
    workflow.add_conditional_edges(
        "sender",
        retry_logic,
        {"sender": "sender", "logger": "logger"}
    )

    # 6. Define Exit Edge
    workflow.add_edge("logger", END)

    # 7. Compile and return the application executable
    return workflow.compile()


# 💡 PRO-TIP: Maintain a default compiled instance at the module level.
# This ensures your current code (`from core.graph import app`) still works 
# without needing any changes across your other files!
app = create_graph()