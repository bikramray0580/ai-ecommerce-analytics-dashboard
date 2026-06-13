# GCP Setup Guide

## Prerequisites
- GCP account with billing enabled
- `gcloud` CLI installed
- `terraform` installed
- Python 3.11+

---

## Step 1 — Create GCP project

```bash
gcloud projects create ecom-pipeline-demo --name="Ecom Pipeline"
gcloud config set project ecom-pipeline-demo
gcloud auth application-default login
```

## Step 2 — Enable required APIs

```bash
gcloud services enable \
  pubsub.googleapis.com \
  dataflow.googleapis.com \
  bigquery.googleapis.com \
  storage.googleapis.com \
  cloudbuild.googleapis.com
```

## Step 3 — Provision infrastructure with Terraform

```bash
cd infra
terraform init
terraform apply \
  -var="project_id=ecom-pipeline-demo" \
  -var="bucket_name=ecom-pipeline-demo-bucket"
```

## Step 4 — Run pipeline locally (DirectRunner)

```bash
cd pipeline
pip install -r requirements.txt
python beam_pipeline.py \
  --runner=DirectRunner \
  --project=ecom-pipeline-demo \
  --local
```

## Step 5 — Run pipeline on Dataflow (cloud)

```bash
python beam_pipeline.py \
  --runner=DataflowRunner \
  --project=ecom-pipeline-demo \
  --region=asia-south1 \
  --staging_location=gs://ecom-pipeline-demo-bucket/staging \
  --temp_location=gs://ecom-pipeline-demo-bucket/temp \
  --streaming
```

## Step 6 — Start event simulator

```bash
cd ingestion
pip install google-cloud-pubsub
python simulator.py \
  --project=ecom-pipeline-demo \
  --topic=ecom-events \
  --rate=5
```

## Step 7 — Start dashboard

```bash
# Backend
cd dashboard/backend
pip install fastapi uvicorn google-cloud-bigquery
GCP_PROJECT_ID=ecom-pipeline-demo uvicorn main:app --reload

# Frontend (new terminal)
cd dashboard/frontend
npm install && npm start
```

## Step 8 — Looker Studio dashboard (bonus)

1. Go to https://lookerstudio.google.com
2. Add data source → BigQuery → ecom_pipeline.raw_events
3. Create charts: revenue over time, top products, funnel

---

## Estimated GCP costs (free tier eligible)

| Service       | Free tier         |
|---------------|-------------------|
| Pub/Sub       | 10 GB/month free  |
| BigQuery      | 10 GB storage + 1 TB queries/month free |
| Cloud Storage | 5 GB free         |
| Dataflow      | NOT free — use DirectRunner for dev |

> New accounts get $300 free credits — enough to run this project for weeks.
