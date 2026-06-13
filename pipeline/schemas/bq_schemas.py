"""
BigQuery table schemas used by the Beam pipeline.
"""

RAW_EVENTS_SCHEMA = {
    "fields": [
        {"name": "event_id",       "type": "STRING",    "mode": "REQUIRED"},
        {"name": "event_type",     "type": "STRING",    "mode": "REQUIRED"},
        {"name": "timestamp",      "type": "TIMESTAMP", "mode": "REQUIRED"},
        {"name": "session_id",     "type": "STRING",    "mode": "NULLABLE"},
        {"name": "user_id",        "type": "STRING",    "mode": "REQUIRED"},
        {"name": "product_id",     "type": "STRING",    "mode": "REQUIRED"},
        {"name": "product_name",   "type": "STRING",    "mode": "REQUIRED"},
        {"name": "category",       "type": "STRING",    "mode": "REQUIRED"},
        {"name": "unit_price",     "type": "FLOAT64",   "mode": "REQUIRED"},
        {"name": "quantity",       "type": "INT64",     "mode": "REQUIRED"},
        {"name": "total_amount",   "type": "FLOAT64",   "mode": "REQUIRED"},
        {"name": "city",           "type": "STRING",    "mode": "REQUIRED"},
        {"name": "payment_method", "type": "STRING",    "mode": "NULLABLE"},
        {"name": "search_query",   "type": "STRING",    "mode": "NULLABLE"},
        {"name": "ingested_at",    "type": "TIMESTAMP", "mode": "REQUIRED"},
    ]
}

SALES_AGGREGATES_SCHEMA = {
    "fields": [
        {"name": "window_start",   "type": "TIMESTAMP", "mode": "REQUIRED"},
        {"name": "window_end",     "type": "TIMESTAMP", "mode": "REQUIRED"},
        {"name": "category",       "type": "STRING",    "mode": "REQUIRED"},
        {"name": "total_orders",   "type": "INT64",     "mode": "REQUIRED"},
        {"name": "total_revenue",  "type": "FLOAT64",   "mode": "REQUIRED"},
        {"name": "avg_order_value","type": "FLOAT64",   "mode": "REQUIRED"},
        {"name": "unique_users",   "type": "INT64",     "mode": "REQUIRED"},
    ]
}

PRODUCT_STATS_SCHEMA = {
    "fields": [
        {"name": "window_start",  "type": "TIMESTAMP", "mode": "REQUIRED"},
        {"name": "product_id",    "type": "STRING",    "mode": "REQUIRED"},
        {"name": "product_name",  "type": "STRING",    "mode": "REQUIRED"},
        {"name": "category",      "type": "STRING",    "mode": "REQUIRED"},
        {"name": "units_sold",    "type": "INT64",     "mode": "REQUIRED"},
        {"name": "revenue",       "type": "FLOAT64",   "mode": "REQUIRED"},
        {"name": "add_to_cart",   "type": "INT64",     "mode": "REQUIRED"},
        {"name": "cart_to_buy_rate","type": "FLOAT64", "mode": "REQUIRED"},
    ]
}
