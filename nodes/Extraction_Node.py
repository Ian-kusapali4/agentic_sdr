import pandas as pd
import psycopg2
import os
from dotenv import load_dotenv

def extraction_node(state):
    print("📥 Extractor: Syncing CSV data to Database...")
    
    try:
        # 1. Load the CSV
        df = pd.read_csv("sdr_stress_test_data.csv")
        
        # 2. Connect to Postgres
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST")
        )
        cur = conn.cursor()

        # 3. Insert/Update logic (Ensures no duplicates)
        for _, row in df.iterrows():
            cur.execute(
                """
                INSERT INTO portfolio_companies (name, last_contact_date, status, phone_number)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (name) DO UPDATE SET 
                    last_contact_date = EXCLUDED.last_contact_date,
                    status = EXCLUDED.status,
                    phone_number = EXCLUDED.phone_number;
                """,
                (row['name'], row['last_contact_date'], row['status'], str(row['phone_number']))
            )
        
        conn.commit()
        cur.close()
        conn.close()
        
        print(f"✅ Extractor: Successfully synced {len(df)} leads to Database.")
        return {**state, "status": "synced"}

    except Exception as e:
        print(f"❌ Extractor Error: {e}")
        return {**state, "status": "extraction_error"}