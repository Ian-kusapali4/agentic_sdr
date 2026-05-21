import psycopg2
import os

def logger_updater_node(state):
    # 1. GUARD: Nothing to log
    if state.get("status") == "empty":
        return state

    lead_id = state.get("lead_id")
    if not lead_id:
        print("❌ Logger Error: No lead_id found in state.")
        return state

    # Connect to Postgres
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST")
        )
        cur = conn.cursor()
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return {**state, "status": "db_error"}

    try:
        if state["status"] == "sent":
            # --- SUCCESS PATH ---
            # 1. Update the contact date (removes from scanner for 30 days)
            cur.execute(
                "UPDATE portfolio_companies SET last_contact_date = NOW(), status = 'Contacted' WHERE id = %s", 
                (lead_id,)
            )
            
            # 2. Log the actual message
            log_text = f"SUCCESS: {state.get('draft_message', 'No message content')}"
            final_status = "completed"
            print(f"🚀 SUCCESS: Contact date updated for {state.get('company_name')}")

        else:
            # --- ERROR/ABORTED PATH ---
            # 1. We do NOT update last_contact_date here so the lead isn't 'lost' for 30 days.
            # 2. Instead, we mark the status as 'Error' so the Scanner skips it in the current run.
            cur.execute(
                "UPDATE portfolio_companies SET status = 'Error' WHERE id = %s", 
                (lead_id,)
            )
            
            log_text = f"ABORTED/ERROR: {state.get('status')} - Check Evolution API log."
            final_status = "failed"
            print(f"⚠️  ERROR FLAG: Lead {lead_id} marked as 'Error' to allow later retry.")

        # --- AUDIT LOGGING ---
        # This keeps a history regardless of success or failure
        cur.execute(
            "INSERT INTO activity_logs (company_id, message_sent, created_at) VALUES (%s, %s, NOW())",
            (lead_id, log_text)
        )
        
        conn.commit()

    except Exception as e:
        print(f"❌ Database error in Logger details: {e}")
        return {**state, "status": "db_error"}
        
    finally:
        cur.close()
        conn.close()
    
    return {**state, "status": final_status}