import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def logger_updater_node(state):
    # GUARD: No lead to process
    if state["status"] == "empty":
        return state

    # Pulling DB settings from .env
    conn = psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST")
    )
    cur = conn.cursor()

    try:
        if state["status"] == "sent":
            # 1. SUCCESS PATH: Update contact date
            cur.execute(
                "UPDATE portfolio_companies SET last_contact_date = NOW() WHERE id = %s", 
                (state["lead_id"],)
            )
            
            # 2. Insert into Audit Logs
            cur.execute(
                "INSERT INTO activity_logs (company_id, message_sent) VALUES (%s, %s)",
                (state["lead_id"], state["draft_message"])
            )
            print(f"✅ Success: Logged outreach for {state['company_name']}")
            final_status = "completed"

        else:
            # 3. FAILURE PATH: Mark as failed so the Scanner skips it next time
            # We update the date so it stays 'hidden' for the next 30 days
            cur.execute(
                "UPDATE portfolio_companies SET last_contact_date = NOW() WHERE id = %s", 
                (state["lead_id"],)
            )
            
            # Log the error reason in activity_logs for debugging
            error_msg = f"FAILED_TO_SEND: {state.get('status', 'unknown_error')}"
            cur.execute(
                "INSERT INTO activity_logs (company_id, message_sent) VALUES (%s, %s)",
                (state["lead_id"], error_msg)
            )
            print(f"⚠️ Marked {state['company_name']} as ATTEMPTED/FAILED to prevent infinite loop.")
            final_status = "failed"

        conn.commit()
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return {**state, "status": "db_error"}
        
    finally:
        cur.close()
        conn.close()
    
    return {**state, "status": final_status}