terraform {
  required_providers {
    google = { source = "hashicorp/google", version = "~> 5.0" }
  }
}

variable "project_id" { description = "GCP project ID" }
variable "region"     { default = "asia-south1" }
variable "bucket_name"{ description = "GCS bucket name (must be globally unique)" }

provider "google" {
  project = var.project_id
  region  = var.region
}

# ── Pub/Sub ──────────────────────────────────────────────────────────────────
resource "google_pubsub_topic" "ecom_events" {
  name = "ecom-events"
}

resource "google_pubsub_subscription" "ecom_events_sub" {
  name  = "ecom-events-sub"
  topic = google_pubsub_topic.ecom_events.name

  ack_deadline_seconds       = 60
  message_retention_duration = "86400s"   # 1 day

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }
}

# ── Cloud Storage ─────────────────────────────────────────────────────────────
resource "google_storage_bucket" "pipeline_bucket" {
  name          = var.bucket_name
  location      = var.region
  force_destroy = true

  lifecycle_rule {
    condition { age = 30 }
    action    { type = "Delete" }
  }
}

# ── BigQuery dataset + tables ─────────────────────────────────────────────────
resource "google_bigquery_dataset" "ecom_pipeline" {
  dataset_id  = "ecom_pipeline"
  location    = var.region
  description = "E-commerce pipeline analytics"
}

resource "google_bigquery_table" "raw_events" {
  dataset_id          = google_bigquery_dataset.ecom_pipeline.dataset_id
  table_id            = "raw_events"
  deletion_protection = false

  time_partitioning {
    type  = "DAY"
    field = "timestamp"
  }

  schema = jsonencode([
    { name = "event_id",       type = "STRING",    mode = "REQUIRED" },
    { name = "event_type",     type = "STRING",    mode = "REQUIRED" },
    { name = "timestamp",      type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "session_id",     type = "STRING",    mode = "NULLABLE" },
    { name = "user_id",        type = "STRING",    mode = "REQUIRED" },
    { name = "product_id",     type = "STRING",    mode = "REQUIRED" },
    { name = "product_name",   type = "STRING",    mode = "REQUIRED" },
    { name = "category",       type = "STRING",    mode = "REQUIRED" },
    { name = "unit_price",     type = "FLOAT64",   mode = "REQUIRED" },
    { name = "quantity",       type = "INT64",     mode = "REQUIRED" },
    { name = "total_amount",   type = "FLOAT64",   mode = "REQUIRED" },
    { name = "city",           type = "STRING",    mode = "REQUIRED" },
    { name = "payment_method", type = "STRING",    mode = "NULLABLE" },
    { name = "search_query",   type = "STRING",    mode = "NULLABLE" },
    { name = "ingested_at",    type = "TIMESTAMP", mode = "REQUIRED" },
  ])
}

resource "google_bigquery_table" "sales_aggregates" {
  dataset_id          = google_bigquery_dataset.ecom_pipeline.dataset_id
  table_id            = "sales_aggregates"
  deletion_protection = false

  time_partitioning {
    type  = "DAY"
    field = "window_start"
  }

  schema = jsonencode([
    { name = "window_start",    type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "window_end",      type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "category",        type = "STRING",    mode = "REQUIRED" },
    { name = "total_orders",    type = "INT64",     mode = "REQUIRED" },
    { name = "total_revenue",   type = "FLOAT64",   mode = "REQUIRED" },
    { name = "avg_order_value", type = "FLOAT64",   mode = "REQUIRED" },
    { name = "unique_users",    type = "INT64",     mode = "REQUIRED" },
  ])
}

# ── Outputs ───────────────────────────────────────────────────────────────────
output "pubsub_topic"    { value = google_pubsub_topic.ecom_events.name }
output "bq_dataset"      { value = google_bigquery_dataset.ecom_pipeline.dataset_id }
output "gcs_bucket"      { value = google_storage_bucket.pipeline_bucket.name }
