import os
import pandas as pd
import psycopg2
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    try:
        return psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT", "5432")
        )
    except psycopg2.OperationalError:
        st.error("🔌 Database Offline: Check if PostgreSQL service is running.")
        st.stop()

def run_update_query(query, params=None):
    """Helper to run mutations securely."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(query, params)
        conn.commit()
    finally:
        cur.close()
        conn.close()

# --- Recovery Operations ---
def db_retry_all_errors():
    run_update_query("UPDATE portfolio_companies SET status = 'Inactive' WHERE status = 'Error'")

def db_release_stuck_leads():
    run_update_query("UPDATE portfolio_companies SET status = 'Inactive' WHERE status IN ('starting', 'Processing')")

def db_wipe_audit_logs():
    run_update_query("TRUNCATE activity_logs")

# --- Data Fetching Operations ---
def fetch_kpi_stats():
    conn = get_db_connection()
    df = pd.read_sql("SELECT status, COUNT(*) FROM portfolio_companies GROUP BY status", conn)
    conn.close()
    return df

def fetch_lead_status(limit=10):
    conn = get_db_connection()
    query = f"SELECT id, name, status, last_contact_date FROM portfolio_companies ORDER BY last_contact_date DESC NULLS LAST LIMIT {limit}"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def fetch_recent_activity(limit=5):
    conn = get_db_connection()
    query = f"""
        SELECT l.created_at, c.name, l.message_sent 
        FROM activity_logs l 
        JOIN portfolio_companies c ON l.company_id = c.id 
        ORDER BY l.created_at DESC LIMIT {limit}
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df