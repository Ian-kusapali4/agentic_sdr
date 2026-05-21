import streamlit as st
from Dashboard.database import fetch_kpi_stats, fetch_lead_status, fetch_recent_activity

def render_main_dashboard():
    # KPI Display
    stats_df = fetch_kpi_stats()
    if not stats_df.empty:
        cols = st.columns(len(stats_df))
        for i, row in stats_df.iterrows():
            cols[i].metric(row['status'].upper(), row['count'])
    else:
        st.info("No system metrics available yet.")

    # Lead List Table
    st.subheader("📋 Current Lead Status")
    leads_df = fetch_lead_status()
    st.table(leads_df)

    # Log Streams Preview
    st.subheader("📜 Recent Activity")
    logs_df = fetch_recent_activity()
    st.dataframe(logs_df, use_container_width=True)