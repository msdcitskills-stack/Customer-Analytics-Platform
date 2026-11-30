import unittest

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_dashboard_renders_and_generates_report(self) -> None:
        script = """
import pandas as pd
from dashboard.render import render_dashboard

data = {
    "monthly_kpis": pd.DataFrame({
        "month": pd.to_datetime(["2023-01-01", "2023-02-01"]),
        "revenue": [100.0, 150.0],
        "orders": [2, 3],
        "active_customers": [2, 3],
        "average_order_value": [50.0, 50.0],
    }),
    "mom_cohort_retention": pd.DataFrame({
        "cohort_month": pd.to_datetime(["2023-01-01", "2023-01-01"]),
        "order_month": pd.to_datetime(["2023-01-01", "2023-02-01"]),
        "month_number": [0, 1],
        "active_customers": [2, 1],
        "cohort_size": [2, 2],
        "retention_rate": [1.0, 0.5],
    }),
    "category_profit_margins": pd.DataFrame({
        "category": ["A", "B"],
        "revenue": [100.0, 150.0],
        "cogs": [50.0, 75.0],
        "gross_margin": [50.0, 75.0],
        "gross_margin_pct": [0.5, 0.5],
        "total_items": [2, 3],
        "returned_items": [0, 1],
        "return_rate": [0.0, 0.33],
    }),
    "customer_segments": pd.DataFrame({
        "user_id": [1, 2],
        "customer_name": ["A User", "B User"],
        "email": ["a@example.test", "b@example.test"],
        "country": ["United States", "Canada"],
        "state": ["CA", "ON"],
        "traffic_source": ["Search", "Email"],
        "age": [25, 30],
        "gender": ["F", "M"],
        "signup_at": pd.to_datetime(["2022-01-01", "2022-02-01"]),
        "recency_days": [10, 120],
        "frequency": [3, 1],
        "monetary": [100.0, 25.0],
        "rfm_segment": ["Champions", "At Risk"],
        "avg_order_value": [33.3, 25.0],
        "tenure_days": [365, 330],
        "cluster": [0, 1],
        "segment_name": ["Champions", "At Risk"],
    }),
    "churn_predictions": pd.DataFrame({
        "user_id": [1, 2],
        "customer_name": ["A User", "B User"],
        "email": ["a@example.test", "b@example.test"],
        "country": ["United States", "Canada"],
        "state": ["CA", "ON"],
        "traffic_source": ["Search", "Email"],
        "segment_name": ["Champions", "At Risk"],
        "recency_days": [10, 120],
        "frequency": [3, 1],
        "monetary": [100.0, 25.0],
        "return_rate": [0.0, 0.3],
        "is_churned": [False, True],
        "churn_probability": [0.1, 0.9],
        "risk_category": ["Low", "High"],
    }),
    "churn_feature_importance": pd.DataFrame({
        "feature": ["frequency", "tenure_days"],
        "importance": [0.4, 0.6],
    }),
}
render_dashboard(data)
"""
        app = AppTest.from_string(script).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, "Customer analytics platform")

        app.get_by_key("generate_executive_report").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.get_by_key("download_executive_report"))


if __name__ == "__main__":
    unittest.main()
