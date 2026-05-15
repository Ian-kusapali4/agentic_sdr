import psycopg2
import requests

# 1. Database Credentials
DB_CONFIG = {
    "host": "localhost",
    "database": "sdr_db",
    "user": "sdr_user",
    "password": "password123"
}

# 2. Evolution API Config
EVO_CONFIG = {
    "url": "http://localhost:8080",
    "instance": "sdr_bot",
    "apikey": "BAD739682E50-4486-B716-FA962A832D49" # Ensure this matches your Instance Token or Global Key
}

def reach_out_to_inactive_leads():
    try:
        # Connect to Postgres
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        # 1. FIX: Added 'phone_number' to the SELECT statement
        query = """
        SELECT id, name, last_contact_date, phone_number 
        FROM portfolio_companies 
        WHERE last_contact_date < NOW() - INTERVAL '30 days';
        """
        cur.execute(query)
        leads = cur.fetchall()

        if not leads:
            print("No inactive leads found today.")
            return

        # 2. FIX: Unpack 4 values instead of 3
        for lead_id, name, last_contact, phone in leads:
            if not phone:
                print(f"⚠️ Skipping {name}: No phone number in database.")
                continue
            
            print(f"Targeting: {name} (Last seen: {last_contact})")
            
            # 3. FIX: Format number with @s.whatsapp.net to bypass "exists:false" bug
            # Evolution API v2 handles JIDs more reliably for un-synced contacts
            whatsapp_id = f"{phone.strip()}@s.whatsapp.net" if "@" not in phone else phone

            payload = {
                "number": "265885371716", 
                "text": f"Hi {name}, this is a live test from my SDR agent!",
                "delay": 1200,
                "linkPreview": False,
                # ADD THIS OPTIONS BLOCK TO BYPASS THE ERROR
                "options": {
                    "presence": "composing",
                    "delay": 2000,
                    "checkNumber": False 
                }
            }
                        
            headers = {
                "apikey": EVO_CONFIG["apikey"],
                "Content-Type": "application/json"
            }

            response = requests.post(
                f"{EVO_CONFIG['url']}/message/sendText/{EVO_CONFIG['instance']}",
                json=payload,
                headers=headers
            )

            if response.status_code in [200, 201]:
                print(f"✅ Message sent to {name}")
                
                # UPDATE DATABASE
                update_query = "UPDATE portfolio_companies SET last_contact_date = NOW() WHERE id = %s"
                cur.execute(update_query, (lead_id,))
                conn.commit()
            else:
                print(f"❌ Failed to send to {name}. Status: {response.status_code}")
                print(f"Response: {response.text}")

        cur.close()
        conn.close()

    except Exception as e:
        print(f"Unexpected Error: {e}")

if __name__ == "__main__":
    reach_out_to_inactive_leads()