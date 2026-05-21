import psycopg2
import os

def scanner_node(state):
    # If the Extractor failed, don't bother scanning
    if state.get("status") == "extraction_error":
        return state

    print("🔎 Scanner: Searching database for leads over 30 days old...")

    try:
        # 1. Connect to Postgres
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST")
        )
        cur = conn.cursor()

        # 2. Query for the next lead that needs a follow-up
        # We grab name AND phone_number because the Extractor just saved them
        query = """
            SELECT id, name, phone_number 
            FROM portfolio_companies 
            WHERE status = 'Inactive' 
            AND (last_contact_date IS NULL OR last_contact_date <= NOW() - INTERVAL '30 days')
            ORDER BY id ASC  -- <--- THIS IS THE CRITICAL LINE
            LIMIT 1;
        """
        
        cur.execute(query)
        result = cur.fetchone()

        cur.close()
        conn.close()

        if result:
            print(f"   ↳ ✅ Found lead: {result[1]} ({result[2]})")
            return {
                **state,
                "lead_id": result[0],
                "company_name": result[1],
                "phone_number": str(result[2]), # Pass the phone number to the Sender
                "status": "found"
            }
        else:
            print("   ℹ️ No inactive leads found in the database.")
            return {**state, "status": "empty"}

    except Exception as e:
        print(f"   ❌ Scanner Error: {e}")
        return {**state, "status": "empty"}