from pathlib import Path

import duckdb

from scripts.config import DASHBOARD_TABLES, DB_PATH, SNAPSHOT_DIR


def export_dashboard_data(
    db_path: str = DB_PATH, output_dir: Path = SNAPSHOT_DIR
) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(db_path, read_only=True)
    try:
        available_tables = {
            row[0] for row in connection.execute("SHOW TABLES").fetchall()
        }
        missing = sorted(set(DASHBOARD_TABLES) - available_tables)
        if missing:
            raise RuntimeError(
                "Cannot export dashboard data; missing tables: " + ", ".join(missing)
            )

        for table_name in DASHBOARD_TABLES:
            output_path = output_dir / f"{table_name}.parquet"
            connection.execute(
                f"COPY (SELECT * FROM {table_name}) TO ? "
                "(FORMAT PARQUET, COMPRESSION ZSTD)",
                [str(output_path)],
            )
            print(f"Exported {table_name} to {output_path}")
    finally:
        connection.close()


if __name__ == "__main__":
    export_dashboard_data()
