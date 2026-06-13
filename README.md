# 🛒 Real-Time E-Commerce Data Pipeline

> End-to-end data engineering pipeline: synthetic e-commerce events flow through **GCP Pub/Sub → Cloud Dataflow (Apache Beam) → BigQuery → React Dashboard**.

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)
![GCP](https://img.shields.io/badge/GCP-Pub%2FSub%20%7C%20Dataflow%20%7C%20BigQuery-4285F4?style=flat-square&logo=googlecloud)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react)
![Apache Beam](https://img.shields.io/badge/Apache%20Beam-2.56-orange?style=flat-square)

---

## 🏗️ Pipeline Architecture

```
[Event Simulator] ──► [FastAPI Ingestor] ──► [GCP Pub/Sub]
                                                    │
                                          [Cloud Dataflow]
                                          (Apache Beam Job)
                                          - Clean & validate
                                          - Enrich with metadata
                                          - Window aggregations
                                               │         │
                                        [BigQuery]  [Cloud Storage]
                                        (analytics)  (raw archive)
                                               │
                              ┌────────────────┴────────────────┐
                        [Looker Studio]               [React Dashboard]
                        (live charts)              (FastAPI + BQ client)
```

---

## 🔧 Tech Stack

| Layer         | Technology                          |
|---------------|-------------------------------------|
| Ingestion     | Python event simulator, FastAPI      |
| Streaming     | GCP Pub/Sub                          |
| Transform     | Apache Beam on Cloud Dataflow        |
| Storage       | BigQuery (analytics) + GCS (archive) |
| Visualization | React 18 + Recharts + FastAPI        |
| Infrastructure| Terraform (GCP resources)            |

---

## 📁 Project Structure

```
ecom-pipeline/
├── ingestion/
│   ├── simulator.py          # Generates fake e-commerce events
│   ├── publisher.py          # Publishes events to Pub/Sub
│   └── api/                  # FastAPI ingestor endpoint
├── pipeline/
│   ├── beam_pipeline.py      # Main Apache Beam job
│   ├── transforms/           # Custom Beam PTransforms
│   └── schemas/              # BigQuery table schemas
├── dashboard/
│   ├── backend/              # FastAPI + BigQuery client
│   └── frontend/             # React + Recharts UI
├── infra/
│   └── main.tf               # Terraform — all GCP resources
├── data/
│   └── sample_events.json    # Local dev sample data
└── docs/
    └── setup.md              # Step-by-step GCP setup guide
```

---

## ⚙️ Quick Start

### 1. GCP Setup
```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
cd infra && terraform init && terraform apply
```

### 2. Run the pipeline
```bash
cd pipeline
pip install -r requirements.txt
python beam_pipeline.py --project=YOUR_PROJECT_ID --runner=DataflowRunner
```

### 3. Start the event simulator
```bash
cd ingestion
python simulator.py --rate=10  # 10 events/second
```

### 4. Start the dashboard
```bash
cd dashboard/backend && uvicorn main:app --reload
cd dashboard/frontend && npm install && npm start
```

---

## 📊 What gets tracked

- Orders placed / revenue by minute
- Top products by sales volume
- Customer session activity
- Failed payment rate
- Inventory depletion alerts

---

## 📄 License
MIT
