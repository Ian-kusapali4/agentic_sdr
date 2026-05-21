def retry_logic(state):
    if state["status"] == "sent":
        return "logger"
        
    # Logic: If we hit an error, go back to sender UNLESS we've tried 3 times.
    if state["status"] == "error" and state.get("retry_count", 0) < 3:
        print(f"🔄 Graph: Triggering retry for {state['company_name']}...")
        return "sender"
        
    return "logger"