import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from nodes.Logger_Updater import logger_updater_node
from nodes.Drafter_Node import drafter_node
from nodes.scanner_node import scanner_node
from nodes.Sender_Node import sender_node
from nodes.Extraction_Node import extraction_node 
from typing import TypedDict

load_dotenv()

class AgentState(TypedDict):
    lead_id: int
    company_name: str
    phone_number: str      
    contact_name: str      
    company_industry: str  
    draft_message: str
    retry_count: int
    status: str

def retry_logic(state):
    if state["status"] == "sent":
        return "logger"
    # Logic: If we hit an error, go back to sender UNLESS we've tried 3 times.
    if state["status"] == "error" and state.get("retry_count", 0) < 3:
        print(f"🔄 Graph: Triggering retry for {state['company_name']}...")
        return "sender"
    return "logger"

# --- Define the Graph Structure ---
workflow = StateGraph(AgentState)

# Notice we don't need the extractor in the compiled graph anymore!
workflow.add_node("scanner", scanner_node)
workflow.add_node("drafter", drafter_node)
workflow.add_node("sender", sender_node)
workflow.add_node("logger", logger_updater_node)

# Start the graph at the Scanner by default
workflow.set_entry_point("scanner") 

# --- RESTORED EDGES: This tells the graph where to go ---
workflow.add_edge("scanner", "drafter")
workflow.add_edge("drafter", "sender")

workflow.add_conditional_edges(
    "sender",
    retry_logic,
    {"sender": "sender", "logger": "logger"}
)

workflow.add_edge("logger", END)

# Compile the Application
app = workflow.compile()

if __name__ == "__main__":
    print("🚀 Starting SDR Agentic Workflow Stress Test...")
    
    # PHASE 1: MANUALLY SYNC ONCE
    print("📥 Initializing Database from CSV...")
    # We call the function directly so it doesn't trigger the whole graph entry point
    extraction_node({"status": "starting", "retry_count": 0})
    print("✅ Database ready.")

    # PHASE 2: THE AUTOMATION LOOP
    while True:
        initial_state = {
            "lead_id": 0,
            "company_name": "",
            "phone_number": "",
            "status": "starting",
            "retry_count": 0
        }

        current_run_status = "starting"

        # Now, app.stream will ALWAYS start at 'scanner'
        for output in app.stream(initial_state, {"configurable": {"thread_id": "stress_test"}}, stream_mode="updates"):
            for node_name, value in output.items():
                print(f"--- 🛠️ Node: {node_name.upper()} ---")
                current_run_status = value.get('status', 'N/A')
                print(f"   📊 Status: {current_run_status}")

        if current_run_status == "empty":
            print("\n🏁 No more leads found. Stress test complete!")
            break
        
        print("\n" + "="*40)
        print("🔄 Moving to next lead...")
        print("="*40 + "\n")