from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

from scripts.config import DASHBOARD_TABLES


@st.cache_data(ttl=300, show_spinner="Loading dashboard data...")
def load_live_tables(db_path: str) -> dict[str, pd.DataFrame]:
    if not Path(db_path).is_file():
        raise FileNotFoundError(
            f"Warehouse not found at {db_path}. To create a synthetic demo, run "
            "`python -m scripts.create_demo_data` followed by "
            "`python run_pipeline.py`. To use the original dataset, place all "
            "seven required CSV files in ecommerce/ before running the pipeline."
        )

    connection = duckdb.connect(db_path, read_only=True)
    try:
        available_tables = {
            row[0] for row in connection.execute("SHOW TABLES").fetchall()
        }
        missing = sorted(set(DASHBOARD_TABLES) - available_tables)
        if missing:
            raise RuntimeError(
                "The warehouse is missing dashboard tables: " + ", ".join(missing)
            )
        return {
            table_name: connection.execute(f"SELECT * FROM {table_name}").df()
            for table_name in DASHBOARD_TABLES
        }
    finally:
        connection.close()


@st.cache_data(ttl=300, show_spinner="Loading dashboard snapshot...")
def load_snapshot_tables(snapshot_dir: str) -> dict[str, pd.DataFrame]:
    snapshot_path = Path(snapshot_dir)
    missing = [
        table_name
        for table_name in DASHBOARD_TABLES
        if not (snapshot_path / f"{table_name}.parquet").is_file()
    ]
    if missing:
        raise FileNotFoundError(
            "Dashboard snapshot is incomplete or missing. Generate it with "
            "python run_pipeline.py. Missing: " + ", ".join(missing)
        )
    return {
        table_name: pd.read_parquet(snapshot_path / f"{table_name}.parquet")
        for table_name in DASHBOARD_TABLES
    }
