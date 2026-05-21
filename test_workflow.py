import os
from dotenv import load_dotenv
from core.graph import app

load_dotenv()

if __name__ == "__main__":
    print("🚀 Starting SDR Agentic Workflow Stress Test...")
    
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

        # The graph starts directly at 'scanner' and queries your existing data
        for output in app.stream(initial_state, {"configurable": {"thread_id": "stress_test"}}, stream_mode="updates"):
            for node_name, value in output.items():
                print(f"--- 🛠️ Node: {node_name.upper()} ---")
                current_run_status = value.get('status', 'N/A')
                print(f"   📊 Status: {current_run_status}")

        if current_run_status == "empty":
            print("\n🏁 No more leads found in Database. Stress test complete!")
            break
        
        print("\n" + "="*40)
        print("🔄 Moving to next lead...")
        print("="*40 + "\n")