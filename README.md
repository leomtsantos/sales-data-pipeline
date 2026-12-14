**English** | [Português (BR)](README.pt-BR.md)

# Sales Data Pipeline

A Python, PostgreSQL, dbt and Docker pipeline that integrates customer, product, order and order-item CSV data into a structured analytical dataset for revenue, sales volume and product performance analysis.

## Architecture

```text
CSV → Python/pandas → PostgreSQL Raw → dbt Staging → dbt Mart → Analytics
```

![Architecture](docs/sales-data-pipeline-architecture.png)

Raw stores source records, Staging cleans and standardizes them, and Mart builds the analytical `fact_sales` table.

## Technologies

Python, pandas, psycopg2, PostgreSQL 16, dbt, Docker Compose, SQL, Git and GitHub.

## Repository structure

- `data/`: customers.csv, products.csv, orders.csv and order_items.csv.
- `src/`: Python ingestion scripts for each source.
- `sql/create_tables.sql`: raw table definitions.
- `ecommerce_dbt/models/staging/`: source definitions, schema tests and staging models.
- `ecommerce_dbt/models/marts/fact_sales.sql`: analytical fact table.
- `docs/`: architecture, lineage and result images.
- `.env.example`, `docker-compose.yml`, `requirements.txt`: local configuration.

## Pipeline

Python loads the four CSV sources into raw tables using `ON CONFLICT DO NOTHING` to prevent duplicate identifiers on repeated loads. dbt transforms these sources into four staging models. The fact table joins orders, items and products at sold-item grain, including order date, customer, product, quantity, price and total value (quantity × price).

![dbt lineage](docs/dbt-lineage.png)

## Data quality

Eight dbt tests check uniqueness and non-null identifiers in staging. The documented end-to-end validation includes ingestion, staging and mart creation, passing tests, lineage, repeated loads without duplicate identifiers and analytical queries.

## Running locally

In PowerShell:

```powershell
git clone https://github.com/leomtsantos/sales-data-pipeline.git
cd sales-data-pipeline
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d
docker compose ps
Get-Content .\sql\create_tables.sql | docker exec -i sales_postgres psql -U postgres -d ecommerce
python .\src\load_customers.py
python .\src\load_products.py
python .\src\load_orders.py
python .\src\load_order_items.py
```

Local environment example:

```env
DB_HOST=127.0.0.1
DB_PORT=5433
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=postgres
```

Host port 5433 avoids conflicts with another local PostgreSQL installation; the container uses 5432.

Configure `%USERPROFILE%\.dbt\profiles.yml`:

```yaml
ecommerce_dbt:
  target: dev
  outputs:
    dev:
      type: postgres
      host: 127.0.0.1
      port: 5433
      user: postgres
      password: postgres
      dbname: ecommerce
      schema: public
      threads: 4
```

```powershell
Set-Location .\ecommerce_dbt
dbt debug
dbt run
dbt test
```

## Results

The transformed data is available in `analytics.fact_sales`.

![Fact table results](docs/fact-sales-result.png)

```sql
SELECT order_id, order_date, customer_id, product_id,
       quantity, price, total_value
FROM analytics.fact_sales
ORDER BY order_date, order_id, product_id;
```

The dataset supports total revenue, revenue by period, top-selling products, quantities by product and order composition.

## Current scope and next steps

The pipeline runs locally with manual ingestion, small data volumes, no automated Python tests and dbt tests concentrated in staging. Potential improvements include end-to-end automation, relationship and business-rule tests, batch or incremental loading, CI/CD, observability and a dashboard connected to the mart.
