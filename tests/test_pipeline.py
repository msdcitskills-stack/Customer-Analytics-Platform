import csv
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import pandas as pd

from run_pipeline import run_pipeline
from scripts.config import RAW_TABLE_FILES
from scripts.create_demo_data import create_demo_data


class PipelineTests(unittest.TestCase):
    def test_demo_data_creation_refuses_to_overwrite_csvs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir) / "ecommerce"
            create_demo_data(data_dir)

            self.assertEqual(
                {path.name for path in data_dir.glob("*.csv")},
                set(RAW_TABLE_FILES.values()),
            )
            with self.assertRaises(FileExistsError):
                create_demo_data(data_dir)

    def _write_csv(self, path: Path, fieldnames: list[str], rows: list[dict]) -> None:
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def _write_fixture(self, data_dir: Path, customer_count: int = 40) -> None:
        data_dir.mkdir(parents=True)
        users = []
        orders = []
        order_items = []
        inventory_items = []
        products = []

        for user_id in range(customer_count):
            users.append({
                "id": user_id,
                "first_name": f"First{user_id}",
                "last_name": f"Last{user_id}",
                "email": f"user{user_id}@example.test",
                "age": 20 + user_id % 40,
                "gender": "F" if user_id % 2 else "M",
                "country": ("United States", "Canada", "United Kingdom")[user_id % 3],
                "state": ("CA", "NY", "TX")[user_id % 3],
                "traffic_source": ("Search", "Email", "Organic")[user_id % 3],
                "created_at": "2021-01-01 00:00:00",
            })

            order_date = (
                datetime(2023, 11, 1) + timedelta(days=user_id % 70)
                if user_id < customer_count // 2
                else datetime(2023, 2, 1) + timedelta(days=user_id % 180)
            )
            for order_number in range(1 + user_id % 3):
                order_id = user_id * 10 + order_number
                product_id = user_id % 4
                inventory_id = order_id
                orders.append({
                    "order_id": order_id,
                    "user_id": user_id,
                    "status": "Complete",
                    "created_at": (order_date - timedelta(days=order_number * 30)).strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                })
                order_items.append({
                    "id": order_id,
                    "order_id": order_id,
                    "product_id": product_id,
                    "inventory_item_id": inventory_id,
                    "status": "Returned" if user_id % 7 == 0 else "Complete",
                    "sale_price": 25 + user_id * 2 + order_number,
                })
                inventory_items.append({
                    "id": inventory_id,
                    "product_id": product_id,
                    "cost": 10 + user_id % 15,
                })

        for product_id in range(4):
            products.append({
                "id": product_id,
                "category": f"Category {product_id}",
                "department": f"Department {product_id % 2}",
                "cost": 12 + product_id,
            })

        self._write_csv(
            data_dir / RAW_TABLE_FILES["users"],
            list(users[0]),
            users,
        )
        self._write_csv(
            data_dir / RAW_TABLE_FILES["orders"],
            list(orders[0]),
            orders,
        )
        self._write_csv(
            data_dir / RAW_TABLE_FILES["order_items"],
            list(order_items[0]),
            order_items,
        )
        self._write_csv(
            data_dir / RAW_TABLE_FILES["inventory_items"],
            list(inventory_items[0]),
            inventory_items,
        )
        self._write_csv(
            data_dir / RAW_TABLE_FILES["products"],
            list(products[0]),
            products,
        )
        self._write_csv(
            data_dir / RAW_TABLE_FILES["distribution_centers"],
            ["id", "name"],
            [{"id": 1, "name": "Test center"}],
        )
        self._write_csv(
            data_dir / RAW_TABLE_FILES["events"],
            ["id", "user_id", "created_at"],
            [{"id": 1, "user_id": 0, "created_at": "2023-01-01 00:00:00"}],
        )

    def test_pipeline_builds_warehouse_models_and_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            data_dir = root / "ecommerce"
            db_path = root / "db" / "ecommerce.duckdb"
            snapshot_dir = root / "snapshot"
            self._write_fixture(data_dir)

            run_pipeline(data_dir, str(db_path), snapshot_dir)

            connection = duckdb.connect(str(db_path), read_only=True)
            try:
                tables = {row[0] for row in connection.execute("SHOW TABLES").fetchall()}
                self.assertTrue({
                    "customer_rfm",
                    "mom_cohort_retention",
                    "category_profit_margins",
                    "monthly_kpis",
                    "customer_segments",
                    "churn_predictions",
                    "churn_feature_importance",
                }.issubset(tables))
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM customer_segments").fetchone()[0],
                    40,
                )
            finally:
                connection.close()

            expected_snapshots = {
                "monthly_kpis.parquet",
                "mom_cohort_retention.parquet",
                "category_profit_margins.parquet",
                "customer_segments.parquet",
                "churn_predictions.parquet",
                "churn_feature_importance.parquet",
            }
            self.assertEqual(
                {path.name for path in snapshot_dir.glob("*.parquet")},
                expected_snapshots,
            )
            for snapshot_name in expected_snapshots:
                self.assertGreater(
                    len(pd.read_parquet(snapshot_dir / snapshot_name)),
                    0,
                    snapshot_name,
                )

    def test_loader_reports_all_missing_csvs(self) -> None:
        from scripts.load_to_duckdb import load_to_duckdb

        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(FileNotFoundError, "users.csv"):
                load_to_duckdb(Path(temp_dir), str(Path(temp_dir) / "db.duckdb"))


if __name__ == "__main__":
    unittest.main()
