"""
FastAPI ingestor — accepts POST /events and publishes to GCP Pub/Sub.
Run: uvicorn api.ingestor:app --reload
"""
import json
import os
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from google.cloud import pubsub_v1

app = FastAPI(title="E-Commerce Event Ingestor")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

PROJECT_ID = os.getenv("GCP_PROJECT_ID", "your-project-id")
TOPIC_ID   = os.getenv("PUBSUB_TOPIC",   "ecom-events")

publisher  = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)


class EcomEvent(BaseModel):
    event_type:     str
    user_id:        str
    product_id:     str
    product_name:   str
    category:       str
    unit_price:     float
    quantity:       int   = Field(ge=1, le=100)
    city:           str
    payment_method: Optional[str] = None
    search_query:   Optional[str] = None


@app.post("/events", status_code=202)
async def ingest_event(event: EcomEvent):
    payload = event.model_dump()
    payload["timestamp"]    = datetime.now(timezone.utc).isoformat()
    payload["total_amount"] = round(payload["unit_price"] * payload["quantity"], 2)

    try:
        future = publisher.publish(topic_path, json.dumps(payload).encode("utf-8"))
        msg_id = future.result(timeout=5)
        return {"status": "published", "message_id": msg_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    return {"status": "ok", "topic": topic_path}
