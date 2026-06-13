"""
Dashboard backend — FastAPI server that queries BigQuery for the React frontend.
Run: uvicorn main:app --reload --port 8000
"""
import os
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from google.cloud import bigquery

app = FastAPI(title="E-Commerce Pipeline Dashboard API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

PROJECT = os.getenv("GCP_PROJECT_ID", "global-justice-499113-v0")
DATASET = os.getenv("BQ_DATASET",     "ecom_pipeline")
client  = bigquery.Client(project=PROJECT)

def q(sql: str) -> list[dict]:
    return [dict(row) for row in client.query(sql).result()]


@app.get("/api/summary")
def summary():
    sql = f"""
        SELECT
            COUNT(*)                                            AS total_events,
            COUNTIF(event_type = 'purchase')                   AS total_orders,
            ROUND(SUM(IF(event_type='purchase', total_amount, 0)), 2) AS total_revenue,
            COUNT(DISTINCT user_id)                            AS unique_users,
            COUNTIF(event_type = 'payment_failed')             AS failed_payments
        FROM `{PROJECT}.{DATASET}.raw_events`
       
    """
    return q(sql)[0]


@app.get("/api/revenue-over-time")
def revenue_over_time(hours: int = Query(6, ge=1, le=48)):
    sql = f"""
        SELECT
            TIMESTAMP_TRUNC(timestamp, MINUTE) AS minute,
            ROUND(SUM(total_amount), 2)         AS revenue,
            COUNT(*)                             AS orders
        FROM `{PROJECT}.{DATASET}.raw_events`
        WHERE event_type = 'purchase'
        GROUP BY minute
        ORDER BY minute
    """
    rows = q(sql)
    for r in rows:
        r["minute"] = r["minute"].isoformat() if hasattr(r["minute"], "isoformat") else str(r["minute"])
    return rows


@app.get("/api/top-products")
def top_products(limit: int = Query(8, ge=1, le=20)):
    sql = f"""
        SELECT
            product_name,
            category,
            SUM(quantity)    AS units_sold,
            ROUND(SUM(total_amount), 2) AS revenue
        FROM `{PROJECT}.{DATASET}.raw_events`
        WHERE event_type = 'purchase'
        GROUP BY product_name, category
        ORDER BY revenue DESC
        LIMIT {limit}
    """
    return q(sql)

@app.get("/api/category-breakdown")
def category_breakdown():
    sql = f"""
        SELECT
            category,
            COUNTIF(event_type = 'purchase')  AS orders,
            ROUND(SUM(IF(event_type='purchase', total_amount, 0)), 2) AS revenue,
            COUNTIF(event_type = 'add_to_cart') AS cart_adds
        FROM `{PROJECT}.{DATASET}.raw_events`
        GROUP BY category
        ORDER BY revenue DESC
    """
    return q(sql)

@app.get("/api/city-stats")
def city_stats():
    sql = f"""
        SELECT
            city,
            COUNT(*)         AS total_events,
            COUNTIF(event_type='purchase') AS orders,
            ROUND(SUM(IF(event_type='purchase', total_amount, 0)), 2) AS revenue
        FROM `{PROJECT}.{DATASET}.raw_events`
        GROUP BY city
        ORDER BY revenue DESC
    """
    return q(sql)

@app.get("/api/recent-events")
def recent_events(limit: int = Query(50, ge=1, le=200)):
    sql = f"""
        SELECT event_type, product_name, category, total_amount, city, timestamp
        FROM `{PROJECT}.{DATASET}.raw_events`
        ORDER BY timestamp DESC
        LIMIT {limit}
    """
    rows = q(sql)
    for r in rows:
        r["timestamp"] = r["timestamp"].isoformat() if hasattr(r["timestamp"], "isoformat") else str(r["timestamp"])
    return rows


@app.get("/api/funnel")
def conversion_funnel():
    sql = f"""
        SELECT
            COUNTIF(event_type='page_view')       AS page_views,
            COUNTIF(event_type='add_to_cart')     AS add_to_cart,
            COUNTIF(event_type='purchase')        AS purchases,
            COUNTIF(event_type='payment_failed')  AS payment_failed
        FROM `{PROJECT}.{DATASET}.raw_events`
        
    """
    return q(sql)[0]
