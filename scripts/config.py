import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_DATE = "2024-01-18"
CHURN_RECENCY_DAYS = 90
DATA_DIR = Path(os.environ.get("CUSTOMER_ANALYTICS_DATA_DIR", PROJECT_ROOT / "ecommerce")).resolve()
DB_PATH = str(
    Path(
        os.environ.get(
            "CUSTOMER_ANALYTICS_DB_PATH",
            PROJECT_ROOT / "db" / "ecommerce.duckdb",
        )
    ).resolve()
)
SQL_DIR = PROJECT_ROOT / "sql"
SNAPSHOT_DIR = Path(
    os.environ.get(
        "CUSTOMER_ANALYTICS_SNAPSHOT_DIR",
        PROJECT_ROOT / "dashboard" / "data",
    )
).resolve()

RAW_TABLE_FILES = {
    "distribution_centers": "distribution_centers.csv",
    "products": "products.csv",
    "users": "users.csv",
    "orders": "orders.csv",
    "order_items": "order_items.csv",
    "inventory_items": "inventory_items.csv",
    "events": "events.csv",
}

DASHBOARD_TABLES = (
    "monthly_kpis",
    "mom_cohort_retention",
    "category_profit_margins",
    "customer_segments",
    "churn_predictions",
    "churn_feature_importance",
)
