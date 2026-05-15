import requests
import os
import time
import random

def sender_node(state):
    # GUARD: Only skip if there is literally NO lead found or a database sync error.
    # We REMOVED "error" from this list so retries can actually run.
    if state.get("status") in ["empty", "extraction_error"]:
        print(f"⏩ Skipping Sender: Current status is {state['status']}")
        return state

    # --- ANTI-BAN LOGIC: RANDOM DELAY ---
    # This now correctly slows down retries instead of infinite looping.
    wait_time = random.uniform(5, 15)
    print(f"⏳ Humanizing flow: Waiting {wait_time:.2f} seconds before sending...")
    time.sleep(wait_time)

    EVO_URL = os.getenv("EVO_URL")
    INSTANCE = os.getenv("EVO_INSTANCE")
    API_KEY = os.getenv("EVO_API_KEY")
    
    url = f"{EVO_URL}/message/sendText/{INSTANCE}"
    headers = {"apikey": API_KEY, "Content-Type": "application/json"}
    
    payload = {
        "number": state["phone_number"], 
        "text": state["draft_message"]
    }

    try:
        print(f"📡 Attempting to send message (Attempt {state.get('retry_count', 0) + 1})...")
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 201:
            print(f"🚀 Success! Message sent to {payload['number']}")
            return {**state, "status": "sent"}
        else:
            print(f"❌ Evolution API Error Code: {response.status_code}")
            return {
                **state, 
                "status": "error", 
                "retry_count": state.get("retry_count", 0) + 1
            }
            
    except Exception as e:
        print(f"❌ Connection Exception: {str(e)}")
        return {
            **state, 
            "status": "error", 
            "retry_count": state.get("retry_count", 0) + 1
        }
        