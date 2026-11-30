from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd
import plotly.express as px
import streamlit as st


def _frame(data: dict[str, Any], name: str) -> pd.DataFrame:
    value = data.get(name)
    return value.copy() if isinstance(value, pd.DataFrame) else pd.DataFrame()


def _number(value: float) -> str:
    return f"{value:,.0f}"


def _money(value: float) -> str:
    return f"${value:,.2f}"


def _report_html(
    revenue: float,
    orders: int,
    customers: int,
    average_order_value: float,
    monthly: pd.DataFrame,
    segments: pd.DataFrame,
    margins: pd.DataFrame,
) -> str:
    monthly_chart = px.line(
        monthly,
        x="month",
        y="revenue",
        title="Monthly revenue",
        labels={"month": "Month", "revenue": "Revenue"},
    ).to_html(full_html=False, include_plotlyjs=True)
    segment_chart = px.bar(
        segments,
        x="segment_name",
        y="customers",
        title="Customers by segment",
        labels={"segment_name": "Segment", "customers": "Customers"},
    ).to_html(full_html=False, include_plotlyjs=False)
    margin_chart = px.bar(
        margins.head(12),
        x="category",
        y="gross_margin_pct",
        title="Gross margin by category",
        labels={"category": "Category", "gross_margin_pct": "Gross margin"},
    ).to_html(full_html=False, include_plotlyjs=False)

    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Customer analytics report</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {{ font-family: Arial, sans-serif; margin: 2rem auto; max-width: 1100px; color: #172033; }}
.metrics {{ display: flex; flex-wrap: wrap; gap: 1rem; }}
.metric {{ background: #f1f5f9; border-radius: .5rem; padding: 1rem; min-width: 170px; }}
h1, h2 {{ color: #123b68; }}
</style></head>
<body>
<h1>Customer analytics executive report</h1>
<p>Summary of the current warehouse analysis.</p>
<div class="metrics">
<div class="metric"><strong>Revenue</strong><br>{_money(revenue)}</div>
<div class="metric"><strong>Orders</strong><br>{_number(orders)}</div>
<div class="metric"><strong>Customers</strong><br>{_number(customers)}</div>
<div class="metric"><strong>Average order value</strong><br>{_money(average_order_value)}</div>
</div>
<h2>Revenue trend</h2>{monthly_chart}
<p>Revenue trend shows how sales change over time and helps identify growth or seasonal dips.</p>
<h2>Customer segments</h2>{segment_chart}
<p>Segment counts summarize the relative size of each behavioral customer group.</p>
<h2>Category margins</h2>{margin_chart}
<p>Gross margin percentages compare category profitability after estimated product costs.</p>
</body></html>"""


def render_dashboard(data: dict[str, Any]) -> None:
    monthly = _frame(data, "monthly_kpis")
    cohorts = _frame(data, "mom_cohort_retention")
    margins = _frame(data, "category_profit_margins")
    customer_segments = _frame(data, "customer_segments")
    churn = _frame(data, "churn_predictions")
    importance = _frame(data, "churn_feature_importance")

    if monthly.empty or customer_segments.empty or churn.empty:
        st.error(
            "The warehouse contains no dashboard data. Run the full pipeline "
            "with the required raw CSV files.",
            title="Dashboard data is empty",
        )
        st.stop()

    revenue = float(monthly["revenue"].sum())
    orders = int(monthly["orders"].sum())
    customers = int(customer_segments["user_id"].nunique())
    average_order_value = revenue / orders if orders else 0.0
    st.title("Customer analytics platform")
    st.caption("Sales performance, customer segments, and churn risk")

    metric_columns = st.columns(4)
    metric_columns[0].metric("Revenue", _money(revenue), border=True)
    metric_columns[1].metric("Orders", _number(orders), border=True)
    metric_columns[2].metric("Customers", _number(customers), border=True)
    metric_columns[3].metric(
        "Average order value", _money(average_order_value), border=True
    )

    executive, business, retention, segments, churn_risk, geography = st.tabs(
        [
            "Executive summary",
            "Business overview",
            "Cohort retention",
            "Customer segments",
            "Churn risk",
            "Geographic",
        ]
    )

    with executive:
        st.subheader("Performance at a glance")
        if not monthly.empty:
            st.line_chart(
                monthly,
                x="month",
                y="revenue",
                alt="Monthly revenue trend",
            )
            st.caption("Monthly revenue highlights overall sales movement and seasonality.")
        if not margins.empty:
            top_categories = margins.sort_values(
                "revenue", ascending=False
            ).head(8)
            st.bar_chart(
                top_categories,
                x="category",
                y="revenue",
                alt="Revenue across the eight largest product categories",
            )
            st.caption("The largest categories show where most customer spending occurs.")
        st.info(
            "Use the business and customer tabs to explore changes in revenue, "
            "retention, segment mix, and churn risk."
        )
        st.session_state.setdefault("executive_report_html", None)
        if st.button("Generate executive report", key="generate_executive_report"):
            segment_counts = (
                customer_segments.groupby("segment_name", as_index=False)
                .size()
                .rename(columns={"size": "customers"})
                .sort_values("customers", ascending=False)
            )
            st.session_state["executive_report_html"] = _report_html(
                revenue,
                orders,
                customers,
                average_order_value,
                monthly,
                segment_counts,
                margins.sort_values("gross_margin_pct", ascending=False),
            )
        if st.session_state["executive_report_html"]:
            st.download_button(
                "Download HTML report",
                data=st.session_state["executive_report_html"],
                file_name="customer_analytics_report.html",
                mime="text/html",
                key="download_executive_report",
            )

    with business:
        st.subheader("Sales and profitability")
        left, right = st.columns(2)
        with left:
            st.line_chart(
                monthly,
                x="month",
                y="revenue",
                alt="Revenue by month",
            )
            st.caption("Revenue is aggregated by the order month.")
        with right:
            if not margins.empty:
                st.bar_chart(
                    margins.sort_values("gross_margin", ascending=False),
                    x="category",
                    y="gross_margin",
                    alt="Gross margin by product category",
                )
                st.caption("Gross margin subtracts estimated item costs from sales.")
        if not monthly.empty:
            st.dataframe(
                monthly,
                hide_index=True,
                alt="Monthly revenue, order counts, and active customers",
            )
        if not margins.empty:
            st.dataframe(
                margins,
                hide_index=True,
                alt="Revenue, costs, and return rates by product category",
            )

    with retention:
        st.subheader("Monthly customer retention")
        if cohorts.empty:
            st.info("No cohort retention data is available.")
        else:
            chart_data = cohorts.copy()
            chart_data["cohort_month"] = pd.to_datetime(chart_data["cohort_month"])
            heatmap = (
                alt.Chart(chart_data)
                .mark_rect()
                .encode(
                    x=alt.X("month_number:O", title="Months since first order"),
                    y=alt.Y("cohort_month:T", title="First-order cohort"),
                    color=alt.Color(
                        "retention_rate:Q",
                        title="Retention",
                        scale=alt.Scale(scheme="blues"),
                        legend=alt.Legend(format=".0%"),
                    ),
                    tooltip=[
                        alt.Tooltip("cohort_month:T", title="Cohort"),
                        alt.Tooltip("month_number:O", title="Month number"),
                        alt.Tooltip("active_customers:Q", title="Active customers"),
                        alt.Tooltip("retention_rate:Q", format=".1%"),
                    ],
                )
                .properties(height=360)
            )
            st.altair_chart(
                heatmap,
                alt="Retention heatmap for customer cohorts over their first year",
            )
            st.caption("Darker cells indicate more customers returning in later months.")
            st.dataframe(
                cohorts,
                hide_index=True,
                alt="Monthly retention rates by acquisition cohort",
            )

    with segments:
        st.subheader("Behavioral customer segments")
        segment_counts = (
            customer_segments.groupby("segment_name", as_index=False)
            .size()
            .rename(columns={"size": "customers"})
            .sort_values("customers", ascending=False)
        )
        st.bar_chart(
            segment_counts,
            x="segment_name",
            y="customers",
            alt="Customer counts by K-means segment",
        )
        st.caption("Segment sizes help compare the reach of each customer group.")
        if "rfm_segment" in customer_segments.columns:
            comparison = pd.crosstab(
                customer_segments["rfm_segment"],
                customer_segments["segment_name"],
            )
            st.dataframe(
                comparison,
                alt="Comparison of rule-based RFM and K-means customer segments",
            )
        scatter = customer_segments[
            ["frequency", "monetary", "segment_name"]
        ].dropna()
        if len(scatter) > 5000:
            scatter = scatter.sample(5000, random_state=42)
        scatter_chart = (
            alt.Chart(scatter)
            .mark_circle(opacity=0.65)
            .encode(
                x=alt.X("frequency:Q", title="Orders"),
                y=alt.Y("monetary:Q", title="Lifetime spend"),
                color=alt.Color("segment_name:N", title="Segment"),
                tooltip=["frequency:Q", "monetary:Q", "segment_name:N"],
            )
        )
        st.altair_chart(
            scatter_chart,
            alt="Customer lifetime spend compared with order frequency by segment",
        )

    with churn_risk:
        st.subheader("Churn risk")
        risk_counts = (
            churn.groupby("risk_category", dropna=False)
            .size()
            .rename("customers")
            .reset_index()
        )
        st.bar_chart(
            risk_counts,
            x="risk_category",
            y="customers",
            alt="Customer counts in each churn risk category",
        )
        st.caption("Risk tiers summarize model-estimated churn probabilities.")
        if not churn.empty:
            histogram = (
                pd.cut(
                    churn["churn_probability"],
                    bins=[i / 10 for i in range(11)],
                    include_lowest=True,
                )
                .value_counts(sort=False)
                .rename_axis("probability_range")
                .rename("customers")
                .reset_index()
            )
            histogram["probability_range"] = histogram["probability_range"].astype(str)
            st.bar_chart(
                histogram,
                x="probability_range",
                y="customers",
                alt="Distribution of predicted churn probabilities",
            )
        if not importance.empty:
            top_features = importance.sort_values(
                "importance", ascending=False
            ).head(12)
            st.bar_chart(
                top_features,
                x="feature",
                y="importance",
                alt="Most important features in the churn model",
            )

        high_risk = churn[churn["risk_category"] == "High"].copy()
        country_options = ["All"] + sorted(
            high_risk["country"].dropna().astype(str).unique().tolist()
        )
        country = st.selectbox("Country", country_options, key="high_risk_country")
        query = st.text_input(
            "Search high-risk customers",
            type="search",
            key="high_risk_search",
        ).strip()
        if country != "All":
            high_risk = high_risk[high_risk["country"] == country]
        if query:
            matches = high_risk["customer_name"].fillna("").str.contains(
                query, case=False, na=False
            ) | high_risk["email"].fillna("").str.contains(
                query, case=False, na=False
            )
            high_risk = high_risk[matches]
        st.caption(f"{len(high_risk):,} high-risk customers match these filters.")
        st.dataframe(
            high_risk.head(1000),
            hide_index=True,
            alt="Searchable list of high-risk customers",
        )
        st.download_button(
            "Download filtered high-risk customers",
            data=high_risk.to_csv(index=False).encode("utf-8"),
            file_name="high_risk_customers.csv",
            mime="text/csv",
            key="download_high_risk",
        )

    with geography:
        st.subheader("Customer geography")
        metric = st.segmented_control(
            "Map measure",
            options=[
                "Lifetime revenue",
                "Customer count",
                "Churn rate",
                "High-risk customers",
            ],
            default="Lifetime revenue",
            key="geographic_metric",
        )
        country_data = churn.dropna(subset=["country"]).groupby("country").agg(
            customers=("user_id", "nunique"),
            revenue=("monetary", "sum"),
            churn_rate=("is_churned", "mean"),
            high_risk=("risk_category", lambda values: (values == "High").sum()),
        ).reset_index()
        value_field = {
            "Lifetime revenue": "revenue",
            "Customer count": "customers",
            "Churn rate": "churn_rate",
            "High-risk customers": "high_risk",
        }[metric]
        if not country_data.empty:
            world_map = px.choropleth(
                country_data,
                locations="country",
                locationmode="country names",
                color=value_field,
                hover_name="country",
                hover_data=["customers", "revenue", "churn_rate", "high_risk"],
                color_continuous_scale="Blues",
                projection="natural earth",
            )
            st.plotly_chart(
                world_map,
                alt=f"World map showing {metric.lower()} by country",
            )
            st.caption("Country shading reflects the selected customer measure.")

        state_data = churn[
            churn["country"].fillna("").str.casefold().isin(
                {"united states", "united states of america", "usa", "us"}
            )
        ].dropna(subset=["state"])
        state_data = state_data.groupby("state").agg(
            customers=("user_id", "nunique"),
            revenue=("monetary", "sum"),
            churn_rate=("is_churned", "mean"),
            high_risk=("risk_category", lambda values: (values == "High").sum()),
        ).reset_index()
        if not state_data.empty:
            state_map = px.choropleth(
                state_data,
                locations="state",
                locationmode="USA-states",
                color=value_field,
                scope="usa",
                hover_name="state",
                hover_data=["customers", "revenue", "churn_rate", "high_risk"],
                color_continuous_scale="Blues",
            )
            st.plotly_chart(
                state_map,
                alt=f"United States map showing {metric.lower()} by state",
            )
            st.caption("State shading reflects the selected measure for U.S. customers.")
        else:
            st.info("No United States state-level customer records are available.")
