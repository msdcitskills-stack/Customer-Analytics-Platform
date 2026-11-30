import duckdb

from scripts.config import ANALYSIS_DATE, CHURN_RECENCY_DAYS, DB_PATH, SQL_DIR

REQUIRED_SOURCE_TABLES = {"orders", "order_items", "products", "users", "inventory_items"}
ANALYTICS_SQL_FILES = (
    "cohort_retention.sql",
    "rfm.sql",
    "category_margins.sql",
    "monthly_kpis.sql",
)


def run_analytics(db_path: str = DB_PATH) -> None:
    connection = duckdb.connect(db_path)
    try:
        available_tables = {
            row[0] for row in connection.execute("SHOW TABLES").fetchall()
        }
        missing = sorted(REQUIRED_SOURCE_TABLES - available_tables)
        if missing:
            raise RuntimeError(
                "The warehouse is missing source tables: " + ", ".join(missing)
            )

        for filename in ANALYTICS_SQL_FILES:
            sql_path = SQL_DIR / filename
            if not sql_path.is_file():
                raise FileNotFoundError(f"Analytics SQL file not found: {sql_path}")
            statement = sql_path.read_text(encoding="utf-8")
            statement = statement.replace("{{ANALYSIS_DATE}}", ANALYSIS_DATE)
            statement = statement.replace(
                "{{CHURN_RECENCY_DAYS}}", str(CHURN_RECENCY_DAYS)
            )
            connection.execute(statement)
            print(f"Created analytics table from {filename}")
    finally:
        connection.close()


if __name__ == "__main__":
    run_analytics()
