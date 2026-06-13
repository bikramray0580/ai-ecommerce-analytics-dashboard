"""
simulator.py — Generates synthetic e-commerce events and publishes to Pub/Sub.

Usage:
    python simulator.py --project=my-gcp-project --topic=ecom-events --rate=5
"""
import argparse
import json
import random
import time
import uuid
from datetime import datetime, timezone
from google.cloud import pubsub_v1

PRODUCTS = [
    {"id": "P001", "name": "Wireless Headphones", "category": "Electronics", "price": 79.99},
    {"id": "P002", "name": "Running Shoes",        "category": "Apparel",     "price": 59.99},
    {"id": "P003", "name": "Coffee Maker",         "category": "Kitchen",     "price": 49.99},
    {"id": "P004", "name": "Yoga Mat",             "category": "Sports",      "price": 29.99},
    {"id": "P005", "name": "Desk Lamp",            "category": "Home",        "price": 34.99},
    {"id": "P006", "name": "Mechanical Keyboard",  "category": "Electronics", "price": 119.99},
    {"id": "P007", "name": "Protein Powder",       "category": "Health",      "price": 44.99},
    {"id": "P008", "name": "Backpack",             "category": "Travel",      "price": 69.99},
]

EVENT_TYPES = ["page_view", "add_to_cart", "remove_from_cart", "purchase", "payment_failed", "search"]
PAYMENT_METHODS = ["credit_card", "debit_card", "upi", "wallet", "net_banking"]
CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Kolkata", "Pune", "Ahmedabad"]

def make_event(event_type: str = None) -> dict:
    etype   = event_type or random.choices(
        EVENT_TYPES, weights=[30, 25, 5, 20, 5, 15]
    )[0]
    product = random.choice(PRODUCTS)
    qty     = random.randint(1, 4)

    event = {
        "event_id":      str(uuid.uuid4()),
        "event_type":    etype,
        "timestamp":     datetime.now(timezone.utc).isoformat(),
        "session_id":    str(uuid.uuid4())[:8],
        "user_id":       f"U{random.randint(1000, 9999)}",
        "product_id":    product["id"],
        "product_name":  product["name"],
        "category":      product["category"],
        "unit_price":    product["price"],
        "quantity":      qty,
        "total_amount":  round(product["price"] * qty, 2),
        "city":          random.choice(CITIES),
        "payment_method": random.choice(PAYMENT_METHODS) if etype == "purchase" else None,
        "search_query":  f"best {product['category'].lower()} products" if etype == "search" else None,
    }
    return event


def simulate(project: str, topic: str, rate: float, max_events: int = 0):
    publisher  = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(project, topic)
    count      = 0
    interval   = 1.0 / rate

    print(f"Publishing to {topic_path} at {rate} events/sec...")

    try:
        while True:
            event   = make_event()
            payload = json.dumps(event).encode("utf-8")
            future  = publisher.publish(topic_path, payload)
            future.result()

            count += 1
            print(f"[{count}] {event['event_type']:20s} | {event['product_name']:25s} | {event['city']}")

            if max_events and count >= max_events:
                print(f"\nDone. Published {count} events.")
                break

            time.sleep(interval)

    except KeyboardInterrupt:
        print(f"\nStopped after {count} events.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project",    required=True, help="GCP project ID")
    parser.add_argument("--topic",      default="ecom-events")
    parser.add_argument("--rate",       type=float, default=2.0, help="Events per second")
    parser.add_argument("--max-events", type=int,   default=0,   help="0 = unlimited")
    args = parser.parse_args()

    simulate(args.project, args.topic, args.rate, args.max_events)
