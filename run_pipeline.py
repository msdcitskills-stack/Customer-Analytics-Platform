import argparse
from pathlib import Path

from scripts.config import DATA_DIR, DB_PATH, SNAPSHOT_DIR
from scripts.export_dashboard_data import export_dashboard_data
from scripts.load_to_duckdb import load_to_duckdb
from scripts.run_analytics import run_analytics
from churn_segmentation import main as run_churn_segmentation


def run_pipeline(
    data_dir: Path = DATA_DIR,
    db_path: str = DB_PATH,
    snapshot_dir: Path = SNAPSHOT_DIR,
) -> None:
    load_to_duckdb(data_dir, db_path)
    run_analytics(db_path)
    run_churn_segmentation(db_path)
    export_dashboard_data(db_path, snapshot_dir)
    print("\nPipeline completed successfully.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the warehouse, analytics, churn models, and dashboard snapshot."
    )
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--db-path", default=DB_PATH)
    parser.add_argument("--snapshot-dir", type=Path, default=SNAPSHOT_DIR)
    args = parser.parse_args()
    try:
        run_pipeline(args.data_dir, args.db_path, args.snapshot_dir)
    except FileNotFoundError as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
