import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.data_access import load_snapshot_tables
from dashboard.render import render_dashboard
from scripts.config import SNAPSHOT_DIR

st.set_page_config(
    page_title="Customer analytics platform",
    page_icon=":material/insights:",
    layout="wide",
)

try:
    dashboard_data = load_snapshot_tables(str(SNAPSHOT_DIR))
except FileNotFoundError as error:
    st.error(str(error), title="Dashboard snapshot unavailable")
    st.stop()

render_dashboard(dashboard_data)
