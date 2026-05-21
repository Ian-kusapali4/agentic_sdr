import streamlit as st
import pandas as pd
import psycopg2
import os
from dotenv import load_dotenv
from core import graph as langgraph_app
from nodes.Extraction_Node import extraction_node # Import your compiled graph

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

st.set_page_config(page_title="SDR Command Center", layout="wide")

# --- CUSTOM CSS FOR BETTER UI ---
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; }
    .status-card { padding: 20px; border-radius: 10px; background-color: #f0f2f6; }
    </style>
    """, unsafe_allow_html=True)

st.title("🛰️ Agentic SDR Command Center")

# --- SIDEBAR: SYSTEM CONTROLS ---
st.sidebar.header("🕹️ System Controls")
if st.sidebar.button("▶️ Start Agent (Single Sweep)", type="primary"):
    st.sidebar.info("Agent is running... check the logs below.")
    
    # This runs the graph logic just like your app.py loop
    initial_state = {"lead_id": 0, "status": "starting", "retry_count": 0}
    
    # Run the graph until it returns 'empty'
    container = st.empty()
    with st.spinner("Agent active..."):
        for output in langgraph_app.stream(initial_state):
            for node, value in output.items():
                # We can print status updates to the sidebar
                st.sidebar.write(f"Node {node}: {value.get('status')}")
    st.sidebar.success("Sweep Complete!")
    st.rerun()

st.sidebar.markdown("---")

st.sidebar.header("📥 Data Ingestion")
uploaded_file = st.sidebar.file_uploader("Upload Leads (CSV)", type=["csv"])

if uploaded_file is not None:
    # Preview the data
    df_preview = pd.read_csv(uploaded_file)
    st.sidebar.write(f"Detected {len(df_preview)} leads.")
    
    if st.sidebar.button("🚀 Sync to Database", type="secondary"):
        with st.spinner("Syncing leads..."):
            try:
                # We save the file temporarily so the Extraction Node can read it
                # Or pass the dataframe directly if your extraction_node supports it
                temp_path = "temp_leads.csv"
                df_preview.to_csv(temp_path, index=False)
                
                # Trigger your existing extraction logic
                extraction_node({"status": "starting", "retry_count": 0})
                
                st.sidebar.success("Database Synced Successfully!")
                os.remove(temp_path) # Clean up
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"Sync Failed: {e}")

st.sidebar.markdown("---")


# 2. THE RECOVERY CONTROLS
st.sidebar.subheader("🛠️ Recovery Tools")

if st.sidebar.button("♻️ Retry All Errors"):
    conn = get_db_connection()
    cur = conn.cursor()
    # Resets 'Error' leads back to 'Inactive' so the Scanner picks them up
    cur.execute("UPDATE portfolio_companies SET status = 'Inactive' WHERE status = 'Error'")
    conn.commit()
    cur.close()
    conn.close()
    st.sidebar.success("Errors cleared! Scanner will retry these leads.")
    st.rerun()

if st.sidebar.button("🔓 Release Stuck Leads"):
    conn = get_db_connection()
    cur = conn.cursor()
    # Resets 'starting' or 'Processing' leads that never finished
    cur.execute("UPDATE portfolio_companies SET status = 'Inactive' WHERE status IN ('starting', 'Processing')")
    conn.commit()
    cur.close()
    conn.close()
    st.sidebar.success("Stuck leads released.")
    st.rerun()

if st.sidebar.button("🧹 Wipe Audit Logs"):
    if st.sidebar.checkbox("Are you sure?"):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("TRUNCATE activity_logs")
        conn.commit()
        cur.close()
        conn.close()
        st.sidebar.warning("Logs wiped.")
        st.rerun()

# --- MAIN DASHBOARD: VISUALS ---
conn = get_db_connection()
stats_df = pd.read_sql("SELECT status, COUNT(*) FROM portfolio_companies GROUP BY status", conn)

# KPI Display
cols = st.columns(len(stats_df))
for i, row in stats_df.iterrows():
    cols[i].metric(row['status'].upper(), row['count'])

# Lead List
st.subheader("📋 Current Lead Status")
leads_df = pd.read_sql("SELECT id, name, status, last_contact_date FROM portfolio_companies ORDER BY last_contact_date DESC NULLS LAST LIMIT 10", conn)
st.table(leads_df)

# Log Preview
st.subheader("📜 Recent Activity")
logs_df = pd.read_sql("""
    SELECT l.created_at, c.name, l.message_sent 
    FROM activity_logs l 
    JOIN portfolio_companies c ON l.company_id = c.id 
    ORDER BY l.created_at DESC LIMIT 5
""", conn)
st.dataframe(logs_df, use_container_width=True)

conn.close()