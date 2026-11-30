import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path

from scripts.config import DATA_DIR, RAW_TABLE_FILES


DEMO_CUSTOMER_COUNT = 200


def create_demo_data(data_dir: Path = DATA_DIR) -> None:
    data_dir = Path(data_dir)
    existing = [
        filename
        for filename in RAW_TABLE_FILES.values()
        if (data_dir / filename).exists()
    ]
    if existing:
        raise FileExistsError(
            f"Refusing to overwrite existing CSV files in {data_dir}: "
            + ", ".join(existing)
        )

    users = []
    orders = []
    order_items = []
    inventory_items = []
    products = []

    for user_id in range(DEMO_CUSTOMER_COUNT):
        is_active = user_id < DEMO_CUSTOMER_COUNT // 2
        users.append({
            "id": user_id,
            "first_name": f"Demo{user_id}",
            "last_name": f"Customer{user_id}",
            "email": f"demo{user_id}@example.test",
            "age": 20 + user_id % 40,
            "gender": "F" if user_id % 2 else "M",
            "country": ("United States", "Canada", "United Kingdom")[user_id % 3],
            "state": ("CA", "NY", "TX")[user_id % 3],
            "traffic_source": ("Search", "Email", "Organic")[user_id % 3],
            "created_at": "2021-01-01 00:00:00",
        })

        order_date = (
            datetime(2023, 11, 1) + timedelta(days=user_id % 70)
            if is_active
            else datetime(2023, 2, 1) + timedelta(days=user_id % 180)
        )
        order_count = 2 + user_id % 3 if is_active else 1 + user_id % 2
        for order_number in range(order_count):
            order_id = user_id * 10 + order_number
            product_id = user_id % 4
            orders.append({
                "order_id": order_id,
                "user_id": user_id,
                "status": "Complete",
                "created_at": (
                    order_date - timedelta(days=order_number * 30)
                ).strftime("%Y-%m-%d %H:%M:%S"),
            })
            order_items.append({
                "id": order_id,
                "order_id": order_id,
                "product_id": product_id,
                "inventory_item_id": order_id,
                "status": (
                    "Returned"
                    if (not is_active and user_id % 3 == 0) or user_id % 7 == 0
                    else "Complete"
                ),
                "sale_price": 25 + user_id * 2 + order_number,
            })
            inventory_items.append({
                "id": order_id,
                "product_id": product_id,
                "cost": 10 + user_id % 15,
            })

    for product_id in range(4):
        products.append({
            "id": product_id,
            "category": f"Demo Category {product_id}",
            "department": f"Demo Department {product_id % 2}",
            "cost": 12 + product_id,
        })

    tables = {
        "distribution_centers": [
            {"id": 1, "name": "Demo distribution center"},
        ],
        "products": products,
        "users": users,
        "orders": orders,
        "order_items": order_items,
        "inventory_items": inventory_items,
        "events": [
            {"id": 1, "user_id": 0, "created_at": "2023-01-01 00:00:00"},
        ],
    }

    data_dir.mkdir(parents=True, exist_ok=True)
    for table_name, rows in tables.items():
        path = data_dir / RAW_TABLE_FILES[table_name]
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Created {path} ({len(rows):,} rows)")

    print(
        f"\nCreated synthetic demo data for {DEMO_CUSTOMER_COUNT} customers. "
        "These records are not from the original theLook dataset."
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create synthetic CSVs for a local dashboard demo."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DATA_DIR,
        help=f"Output directory (default: {DATA_DIR})",
    )
    args = parser.parse_args()
    create_demo_data(args.data_dir)


if __name__ == "__main__":
    main()
