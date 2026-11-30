from pathlib import Path

import duckdb

from scripts.config import DATA_DIR, DB_PATH, RAW_TABLE_FILES


def load_to_duckdb(data_dir: Path = DATA_DIR, db_path: str = DB_PATH) -> None:
    data_dir = Path(data_dir)
    missing = [
        filename
        for filename in RAW_TABLE_FILES.values()
        if not (data_dir / filename).is_file()
    ]
    if missing:
        missing_list = ", ".join(missing)
        raise FileNotFoundError(
            f"Missing required CSV files in {data_dir}: {missing_list}"
        )

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(db_path)
    try:
        for table_name, filename in RAW_TABLE_FILES.items():
            csv_path = str(data_dir / filename)
            connection.execute(
                f"""
                CREATE OR REPLACE TABLE {table_name} AS
                SELECT * FROM read_csv_auto(?, header = true)
                """,
                [csv_path],
            )
            row_count = connection.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]
            print(f"Loaded {table_name}: {row_count:,} rows")
    finally:
        connection.close()


if __name__ == "__main__":
    load_to_duckdb()
