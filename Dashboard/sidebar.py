import os
import pandas as pd
import streamlit as st
from Dashboard.database import db_retry_all_errors, db_release_stuck_leads, db_wipe_audit_logs

def render_sidebar(langgraph_app, extraction_node):
    st.sidebar.header("🕹️ System Controls")
    
    # 1. Start Agent Loop
    if st.sidebar.button("▶️ Start Agent (Single Sweep)", type="primary"):
        st.sidebar.info("Agent is running... check the logs below.")
        initial_state = {"lead_id": 0, "status": "starting", "retry_count": 0}
        
        with st.spinner("Agent active..."):
            for output in langgraph_app.stream(initial_state):
                for node, value in output.items():
                    st.sidebar.write(f"Node {node}: {value.get('status')}")
        st.sidebar.success("Sweep Complete!")
        st.rerun()

    st.sidebar.markdown("---")

    # 2. Data Ingestion
    st.sidebar.header("📥 Data Ingestion")
    uploaded_file = st.sidebar.file_uploader("Upload Leads (CSV)", type=["csv"])

    if uploaded_file is not None:
        df_preview = pd.read_csv(uploaded_file)
        st.sidebar.write(f"Detected {len(df_preview)} leads.")
        
        if st.sidebar.button("🚀 Sync to Database", type="secondary"):
            with st.spinner("Syncing leads..."):
                try:
                    temp_path = "temp_leads.csv"
                    df_preview.to_csv(temp_path, index=False)
                    
                    # Trigger your compiled extraction logic node
                    extraction_node({"status": "starting", "retry_count": 0})
                    
                    st.sidebar.success("Database Synced Successfully!")
                    os.remove(temp_path)
                    st.rerun()
                except Exception as e:
                    st.sidebar.error(f"Sync Failed: {e}")

    st.sidebar.markdown("---")

    # 3. Recovery Controls
    st.sidebar.subheader("🛠️ Recovery Tools")

    if st.sidebar.button("♻️ Retry All Errors"):
        db_retry_all_errors()
        st.sidebar.success("Errors cleared! Scanner will retry these leads.")
        st.rerun()

    if st.sidebar.button("🔓 Release Stuck Leads"):
        db_release_stuck_leads()
        st.sidebar.success("Stuck leads released.")
        st.rerun()

    if st.sidebar.button("🧹 Wipe Audit Logs"):
        if st.sidebar.checkbox("Are you sure?"):
            db_wipe_audit_logs()
            st.sidebar.warning("Logs wiped.")
            st.rerun()