# Customer Analytics & Churn Prediction Platform

**Authors:** Pratham and Ansh

The **Customer Analytics Platform** is an end-to-end, local analytics project for an e-commerce business. It ingests raw theLook eCommerce CSV data, stores it in a DuckDB analytical warehouse, calculates customer and sales metrics with SQL, performs customer segmentation and churn-risk modeling with scikit-learn, and presents the results through an interactive Streamlit dashboard.

The project demonstrates a complete analytics workflow:

**Raw data → DuckDB warehouse → SQL analytics → machine learning → interactive dashboard**

It is designed to run on a laptop without a cloud database or paid data service. Once the pipeline has generated the dashboard snapshot, the dashboard can also run without a live DuckDB warehouse.

---

## Table of Contents

- [Project Objectives](#project-objectives)
- [What the Project Does](#what-the-project-does)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Dataset](#dataset)
- [SQL Analytics](#sql-analytics)
- [Customer Segmentation](#customer-segmentation)
- [Churn Prediction](#churn-prediction)
- [Dashboard Features](#dashboard-features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Running the Project](#running-the-project)
- [Configuration](#configuration)
- [Running Tests](#running-tests)
- [Data and Model Definitions](#data-and-model-definitions)
- [Limitations](#limitations)
- [Skills Demonstrated](#skills-demonstrated)
- [Possible Future Enhancements](#possible-future-enhancements)

---

## Project Objectives

This project answers common e-commerce customer and revenue questions:

- How much revenue and how many orders has the business generated?
- How many customers are active, and how does activity change over time?
- Which product categories generate the most revenue and the strongest gross margins?
- How well do acquisition cohorts retain their customers?
- Which customers belong to high-value, loyal, or inactive segments?
- Which customers are most likely to churn?
- Which countries and U.S. states contribute the most customers and revenue?
- Which customer-level factors are associated with predicted churn risk?

The output is suitable for:

- Executive revenue monitoring
- Cohort-based retention analysis
- Customer segmentation and targeting
- Churn-risk prioritization
- Category profitability review
- Geographic sales analysis
- Demonstrating a reproducible analytics and machine-learning pipeline

---

## What the Project Does

### 1. Loads raw e-commerce data

`scripts/load_to_duckdb.py` validates all seven required CSV files and uses DuckDB's `read_csv_auto` function to create replacement warehouse tables. The generated database is:

```text
db/ecommerce.duckdb
```

### 2. Runs analytical SQL

`scripts/run_analytics.py` executes the SQL files in `sql/` and creates tables for:

- Monthly sales KPIs
- Cohort retention
- RFM customer scores and segments
- Category revenue, cost, margin, and return metrics

### 3. Builds customer segments

`churn_segmentation.py` uses RFM values to perform K-Means clustering and ranks candidate cluster sizes using a silhouette score.

### 4. Predicts churn risk

The same module trains a Random Forest classifier to estimate each customer's probability of churn. Each customer receives a low, medium, or high risk category.

### 5. Exports an analytical snapshot

`scripts/export_dashboard_data.py` copies the dashboard tables from DuckDB into compressed Parquet files under `dashboard/data/`.

### 6. Displays results interactively

The Streamlit dashboard provides six sections:

- Executive summary
- Business overview
- Cohort retention
- Customer segments
- Churn risk
- Geographic analysis

It also allows users to generate and download a standalone HTML executive report.

---

## Technology Stack

| Area | Technology | Purpose |
|---|---|---|
| Programming language | Python | Pipeline, analytics, machine learning, dashboard |
| Analytical database | DuckDB | Fast embedded SQL warehouse |
| Data manipulation | pandas, NumPy | DataFrame processing and numerical operations |
| SQL | DuckDB SQL | CTEs, window functions, date functions, conditional aggregation |
| Machine learning | scikit-learn | K-Means, Random Forest, preprocessing, train/test split |
| Dashboard | Streamlit | Interactive browser UI |
| Charts | Altair, Plotly | Standard charts, cohort heatmaps, and geographic maps |
| Snapshot format | Apache Parquet | Compressed, database-independent dashboard data |
| Testing | Python unittest, Streamlit AppTest | Synthetic pipeline and dashboard tests |

Main packages are defined in `requirements.txt`.

---

## System Architecture

```text
theLook eCommerce CSV exports
        |
        v
scripts/load_to_duckdb.py
        |
        v
db/ecommerce.duckdb
├── distribution_centers
├── products
├── users
├── orders
├── order_items
├── inventory_items
└── events
        |
        v
scripts/run_analytics.py
        |
        v
SQL analysis tables
├── customer_rfm
├── mom_cohort_retention
├── category_profit_margins
└── monthly_kpis
        |
        v
churn_segmentation.py
        |
        v
Machine-learning tables
├── customer_segments
├── churn_predictions
└── churn_feature_importance
        |
        +-------------------------------+
        v                               v
dashboard/app.py                 scripts/export_dashboard_data.py
Live warehouse mode                      |
                                         v
                              dashboard/data/*.parquet
                                         |
                                         v
                              dashboard/app_snapshot.py
                              Self-contained snapshot mode
```

The complete workflow is orchestrated by `run_pipeline.py`.

---

## Dataset

This project uses the **theLook eCommerce** dataset, a realistic synthetic e-commerce dataset that can be exported from the public BigQuery dataset `bigquery-public-data.thelook_ecommerce`.

The pipeline requires the following files in `ecommerce/`:

| CSV file | Warehouse table | Expected contents |
|---|---|---|
| `distribution_centers.csv` | `distribution_centers` | Warehouse locations |
| `products.csv` | `products` | Product category, department, cost, and retail information |
| `users.csv` | `users` | Customer profiles and demographics |
| `orders.csv` | `orders` | Order status and timestamps |
| `order_items.csv` | `order_items` | Items, sale prices, statuses, and inventory references |
| `inventory_items.csv` | `inventory_items` | Per-item inventory and cost information |
| `events.csv` | `events` | Customer web/session event data |

The raw files and generated DuckDB database are intentionally excluded by `.gitignore`. They must be produced locally or otherwise supplied before running the pipeline.

### Create local demo data

If you do not have the original theLook CSV exports, create a synthetic
200-customer dataset to try the pipeline and dashboard:

```powershell
python -m scripts.create_demo_data
python run_pipeline.py
python -m streamlit run dashboard/app.py
```

The generated records are clearly marked as demo data and are not the original
theLook dataset. The generator refuses to overwrite any of the seven CSV files
if they already exist in the target directory. To use the original dataset,
place its seven CSV exports in `ecommerce/` and run the pipeline instead.

### Fixed analysis date

The project uses:

```text
ANALYSIS_DATE = 2024-01-18
CHURN_RECENCY_DAYS = 90
```

Using a fixed analysis date makes recency, tenure, churn labels, and cohort calculations reproducible regardless of the date on which the pipeline is rerun.

---

## SQL Analytics

### Monthly KPIs

`sql/monthly_kpis.sql` creates `monthly_kpis` with:

- Month
- Revenue
- Distinct order count
- Active customer count
- Average order value

Cancelled orders are excluded.

### Cohort Retention

`sql/cohort_retention.sql` creates `mom_cohort_retention`.

The SQL:

1. Finds the month of each customer's first non-cancelled order.
2. Calculates subsequent active order months.
3. Measures the difference in months from acquisition.
4. Divides active customers by the original cohort size.
5. Retains month numbers zero through twelve.

The output is used to generate a retention heatmap.

### RFM Analysis

`sql/rfm.sql` creates `customer_rfm` with:

- Customer identity and profile fields
- Signup date
- First and latest order dates
- Recency
- Frequency
- Monetary value
- RFM quintile scores
- Rule-based RFM segment
- Churn label

Frequency counts distinct non-cancelled orders. Monetary value sums sale prices for non-cancelled orders.

The SQL assigns the five RFM dimensions using `NTILE(5)`:

| RFM segment | General logic |
|---|---|
| Champions | Recent, frequent, and high-spending customers |
| Loyal Customers | Recent customers with high purchase frequency |
| Potential Loyalists | Recent customers with low frequency |
| At Risk | Less recent customers with relatively high frequency |
| Lost / Inactive | Less recent customers with low frequency |
| Hibernating | Customers not matching the stronger rules above |

The base churn label is `True` when the customer has no order or has not ordered for more than 90 days relative to `ANALYSIS_DATE`.

### Category Profitability

`sql/category_margins.sql` creates `category_profit_margins`.

For each product category, it calculates:

- Revenue
- COGS
- Gross margin
- Gross margin percentage
- Number of items
- Returned items
- Return rate

COGS prefers the cost in `inventory_items` and falls back to the product cost.

---

## Customer Segmentation

`churn_segmentation.py` creates `customer_segments` from RFM values.

### Method

1. Select recency, frequency, and monetary values.
2. Apply `log1p` to reduce skew.
3. Standardize all three features.
4. Test K-Means models with `k` from 3 through 6.
5. Compare candidate models using silhouette score.
6. Select the value of `k` with the strongest silhouette score.
7. Rank clusters by a composite RFM value score.
8. Map clusters to business-friendly names.

The project limits the candidate segment count to 3–6 and uses a reproducible random state.

### Possible segment names

- Champions
- Loyal Customers
- Potential Loyalists
- At Risk
- Hibernating
- Lost / Inactive

The final set depends on the value of `k` selected from the data.

---

## Churn Prediction

The project also creates `churn_predictions` and `churn_feature_importance`.

### Target variable

The target is `customer_rfm.is_churned`, which is derived from recency and the 90-day inactivity threshold. Recency itself is not passed to the classifier, preventing direct leakage from the variable that defines the target.

### Features

Numeric features include:

- Age
- Frequency
- Monetary value
- Average order value
- Tenure
- Total items
- Returned items
- Return rate
- Number of categories
- Number of departments
- Days from signup to first order

Categorical features include:

- Gender
- Traffic source
- Grouped country

### Model

The churn classifier is a scikit-learn pipeline containing:

- One-hot encoding for categorical features
- Passthrough numeric features
- `RandomForestClassifier`
- 300 trees
- Maximum depth of 12
- Minimum leaf size of 20
- Balanced class weights

The data is split into 80% training and 20% test records using stratified sampling. The pipeline reports:

- Classification report
- Confusion matrix
- ROC-AUC
- Top feature importances

The classifier predicts churn probability for all customers and creates the following risk tiers:

| Risk tier | Probability range |
|---|---|
| Low | Less than 0.40 |
| Medium | 0.40 to below 0.70 |
| High | 0.70 or higher |

`churn_predictions` contains customer identifiers, segment membership, RFM values, return behavior, churn probability, and risk tier.

> Churn predictions are decision-support estimates, not guarantees of future customer behavior.

---

## Dashboard Features

### Live warehouse dashboard

```bash
streamlit run dashboard/app.py
```

This mode loads the latest tables directly from `db/ecommerce.duckdb`. Data is cached for five minutes.

### Snapshot dashboard

```bash
streamlit run dashboard/app_snapshot.py
```

This mode loads the generated Parquet files from `dashboard/data/` and does not require DuckDB to remain running. It is useful for a portable demo or deployment from a snapshot.

### Executive Summary

- Four headline metrics: revenue, orders, customers, and average order value
- Monthly revenue trend
- Revenue by leading product category
- One-click executive HTML report

### Business Overview

- Monthly revenue chart
- Gross margin by product category
- Monthly KPI table
- Category profitability table

### Cohort Retention

- Customer acquisition-cohort heatmap
- Retention rate by months since first order
- Cohort data table
- Cohort sizes and active-customer counts

### Customer Segments

- Customer count by K-Means segment
- K-Means and rule-based RFM segment comparison
- Frequency-versus-monetary scatter plot
- Segment membership data

The scatter plot uses a deterministic sample of at most 5,000 customers for large datasets.

### Churn Risk

- Low, medium, and high-risk customer counts
- Churn-probability distribution
- Churn feature importance
- Country filter
- Customer name and email search
- Filtered high-risk customer table
- Downloadable CSV of filtered high-risk customers

### Geographic Analysis

- World country choropleth
- U.S. state choropleth
- Selectable measure:
  - Lifetime revenue
  - Customer count
  - Churn rate
  - High-risk customers

---

## Project Structure

```text
Customer Analytics Platform/
├── dashboard/
│   ├── app.py                  # Live-DuckDB Streamlit entry point
│   ├── app_snapshot.py         # Parquet-snapshot Streamlit entry point
│   ├── data_access.py          # Live and snapshot table loaders
│   ├── render.py               # Shared dashboard UI and report generation
│   └── data/                   # Generated Parquet snapshot
├── db/
│   └── ecommerce.duckdb        # Generated analytical warehouse
├── ecommerce/
│   └── *.csv                   # Required raw CSV exports
├── scripts/
│   ├── config.py               # Shared paths and analysis constants
│   ├── load_to_duckdb.py       # Raw CSV loader
│   ├── run_analytics.py        # SQL analytics runner
│   └── export_dashboard_data.py  # Dashboard snapshot exporter
├── sql/
│   ├── category_margins.sql
│   ├── cohort_retention.sql
│   ├── monthly_kpis.sql
│   └── rfm.sql
├── tests/
│   ├── test_pipeline.py        # Synthetic end-to-end pipeline tests
│   └── test_dashboard.py       # Streamlit dashboard rendering test
├── churn_segmentation.py        # Segmentation and churn model
├── run_pipeline.py              # Full pipeline entry point
├── requirements.txt             # Python dependencies
└── README.md
```

---

## Getting Started

### Prerequisites

- Windows, macOS, or Linux
- Python 3.10 or later
- Internet access only for package installation and dataset export
- Seven theLook eCommerce CSV files

### 1. Clone the repository

```bash
git clone <repository-url>
cd "Customer Analytics Platform"
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```bat
venv\Scripts\activate.bat
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Add the raw dataset

Export these seven tables from theLook eCommerce:

- `distribution_centers`
- `products`
- `users`
- `orders`
- `order_items`
- `inventory_items`
- `events`

Place the resulting CSV files directly inside `ecommerce/` with the exact filenames listed in [Dataset](#dataset).

---

## Running the Project

### Run the entire pipeline

```bash
python run_pipeline.py
```

The pipeline:

1. Loads the seven CSV files.
2. Creates the DuckDB warehouse.
3. Runs all analytics SQL.
4. Creates customer segments.
5. Trains the churn model.
6. Writes ML output tables.
7. Exports Parquet dashboard files.

If a required CSV is missing, the loader reports the exact missing filenames.

### Run using custom locations

```bash
python run_pipeline.py ^
  --data-dir "C:\data\ecommerce" ^
  --db-path "C:\data\ecommerce.duckdb" ^
  --snapshot-dir "C:\data\dashboard"
```

On PowerShell, use the backtick character instead of `^` for line continuation if the command is split across lines.

### Launch the live dashboard

```bash
streamlit run dashboard/app.py
```

### Launch the snapshot dashboard

```bash
streamlit run dashboard/app_snapshot.py
```

### Run pipeline stages individually

```bash
python scripts/load_to_duckdb.py
python scripts/run_analytics.py
python churn_segmentation.py
python scripts/export_dashboard_data.py
```

Each stage assumes that its required preceding stages have completed.

---

## Configuration

The shared configuration is in `scripts/config.py`.

| Setting | Default | Environment variable |
|---|---|---|
| Data directory | `ecommerce/` | `CUSTOMER_ANALYTICS_DATA_DIR` |
| DuckDB path | `db/ecommerce.duckdb` | `CUSTOMER_ANALYTICS_DB_PATH` |
| Snapshot directory | `dashboard/data/` | `CUSTOMER_ANALYTICS_SNAPSHOT_DIR` |
| Analysis date | `2024-01-18` | Edit in `scripts/config.py` |
| Churn inactivity period | 90 days | Edit in `scripts/config.py` |

Example Windows environment configuration:

```powershell
$env:CUSTOMER_ANALYTICS_DATA_DIR="D:\data\ecommerce"
$env:CUSTOMER_ANALYTICS_DB_PATH="D:\data\ecommerce.duckdb"
$env:CUSTOMER_ANALYTICS_SNAPSHOT_DIR="D:\data\dashboard"
python run_pipeline.py
```

Environment variables are read when Python starts, so restart the application or Streamlit process after changing them.

---

## Running Tests

The test suite creates small synthetic datasets in temporary directories. It does not require the full theLook dataset.

Run all tests:

```bash
python -m unittest discover -v
```

Run the pipeline test only:

```bash
python -m unittest tests.test_pipeline -v
```

Run the dashboard test only:

```bash
python -m unittest tests.test_dashboard -v
```

The tests verify that:

- All required raw CSV files are validated.
- The warehouse and derived tables are created.
- Customer segmentation output is present.
- Churn prediction output is present.
- The expected Parquet snapshot files are exported.
- The dashboard renders with synthetic data.
- The HTML report button generates a downloadable report.

---

## Data and Model Definitions

### Revenue

Revenue is the sum of `order_items.sale_price` for non-cancelled orders.

### Orders

The monthly order count is the count of distinct order IDs for non-cancelled orders.

### Customer

A customer is a record in `users`. The dashboard customer count is based on unique customer IDs in the customer segment table.

### Gross Margin

```text
Gross margin = sale price - item cost
Gross margin % = gross margin / sale price
```

The category SQL prefers `inventory_items.cost` and falls back to `products.cost`.

### Recency

Recency is the number of days between the customer's most recent non-cancelled order and the fixed analysis date. Customers with no order use their signup date instead.

### Frequency

Frequency is the number of distinct non-cancelled orders.

### Monetary

Monetary value is the sum of sale prices across non-cancelled orders.

### Churn

The project defines churn as a customer who has never ordered or whose latest non-cancelled order is more than 90 days before the analysis date.

This definition is suitable for this project but is not a universal business definition. Production systems should define churn according to the organization's sales cycle and customer lifecycle.

---

## Limitations

- Raw e-commerce data is not included in the repository.
- The dashboard snapshot is generated locally and must be committed or deployed separately if used in snapshot mode.
- Results vary with the exported dataset and analysis date.
- The churn model is a supervised project model with a label derived from inactivity; it is not a guaranteed churn forecast.
- The model does not include a saved production model artifact or a separate deployment API.
- `events` and `distribution_centers` are loaded into DuckDB but are not the primary source tables in the current analytical queries.
- No automated hyperparameter search or cross-validation framework is included.
- Geographic maps depend on recognizable country and state names.
- The HTML report is generated from the currently loaded dashboard data.
- Synthetic tests validate the pipeline and dashboard behavior but do not prove model quality on every real dataset.

---

## Skills Demonstrated

- SQL data modeling with CTEs and analytical windows
- RFM analysis and rule-based customer segmentation
- Cohort retention analysis
- Category and monthly KPI reporting
- DuckDB ETL from CSV to analytical tables
- K-Means clustering and silhouette-based model selection
- Random Forest classification
- Class imbalance handling
- Feature preparation for numeric and categorical data
- Feature importance interpretation
- Reproducible Python pipeline design
- Streamlit dashboard development
- Altair and Plotly visualization
- Parquet snapshot export
- Synthetic end-to-end testing
- Environment and path configuration

---

## Possible Future Enhancements

- Deploy the snapshot dashboard to a public Streamlit environment
- Add date-range and department filters
- Add per-customer 360-degree drill-down pages
- Add order history and campaign response data
- Add ROC curve, precision-recall curve, and confusion-matrix diagnostics
- Add cross-validation and model comparison
- Persist a serialized trained model and preprocessing pipeline
- Schedule automatic pipeline refreshes
- Add database migration or schema-validation tooling
- Add authentication for sensitive customer information
- Use a production BI warehouse and orchestration tool
