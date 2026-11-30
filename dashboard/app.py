import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.data_access import load_live_tables
from dashboard.render import render_dashboard
from scripts.config import DB_PATH

st.set_page_config(
    page_title="Customer analytics platform",
    page_icon=":material/insights:",
    layout="wide",
)

try:
    dashboard_data = load_live_tables(DB_PATH)
except (FileNotFoundError, RuntimeError) as error:
    st.error(str(error), title="Live warehouse unavailable")
    st.stop()

render_dashboard(dashboard_data)
