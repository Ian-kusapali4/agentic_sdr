import os
import sys

# Track down the parent root directory (agentic_sdr) and expose it to Python
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)

import streamlit as st

from core.graph import app as langgraph_app
from nodes.Extraction_Node import extraction_node
from Dashboard.sidebar import render_sidebar
from Dashboard.views import render_main_dashboard

st.set_page_config(page_title="SDR Command Center", layout="wide")

st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; }
    .status-card { padding: 20px; border-radius: 10px; background-color: #f0f2f6; }
    </style>
    """, unsafe_allow_html=True)

st.title("🛰️ Agentic SDR Command Center")

render_sidebar(langgraph_app, extraction_node)
render_main_dashboard()