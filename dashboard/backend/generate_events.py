import json
import random
from datetime import datetime, timedelta, timezone

cities = [
    "Mumbai", "Delhi", "Bangalore", "Chennai",
    "Hyderabad", "Pune", "Kolkata", "Ahmedabad"
]

products = [
    ("Wireless Headphones", "Electronics", 79.99),
    ("Mechanical Keyboard", "Electronics", 119.99),
    ("Gaming Mouse", "Electronics", 39.99),
    ("Bluetooth Speaker", "Electronics", 59.99),
    ("Smart Watch", "Electronics", 149.99),

    ("Running Shoes", "Apparel", 59.99),
    ("Sports T-Shirt", "Apparel", 19.99),
    ("Denim Jeans", "Apparel", 49.99),
    ("Jacket", "Apparel", 89.99),

    ("Coffee Maker", "Kitchen", 49.99),
    ("Mixer Grinder", "Kitchen", 69.99),
    ("Air Fryer", "Kitchen", 99.99),

    ("Yoga Mat", "Sports", 29.99),
    ("Dumbbell Set", "Sports", 79.99),
    ("Cricket Bat", "Sports", 59.99),

    ("Novel Book", "Books", 14.99),
    ("Programming Guide", "Books", 29.99),

    ("Face Wash", "Beauty", 9.99),
    ("Perfume", "Beauty", 39.99),
    ("Shampoo", "Beauty", 12.99),
]

payment_methods = [
    "upi",
    "credit_card",
    "debit_card",
    "net_banking"
]

event_types = (
    ["page_view"] * 400 +
    ["add_to_cart"] * 300 +
    ["purchase"] * 250 +
    ["payment_failed"] * 50
)

random.shuffle(event_types)

now = datetime.now(timezone.utc)

with open("sample_events_1000.json", "w", encoding="utf-8") as f:

    for i, event_type in enumerate(event_types, start=1):

        product_name, category, unit_price = random.choice(products)

        quantity = random.randint(1, 4)
        total_amount = round(unit_price * quantity, 2)

        event_time = now - timedelta(
            hours=random.randint(0, 24),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )

        record = {
            "event_id": f"e{i:05d}",
            "event_type": event_type,
            "timestamp": event_time.isoformat().replace("+00:00", "Z"),
            "session_id": f"s{random.randint(1000,9999)}",
            "user_id": f"U{random.randint(1000,9999)}",
            "product_id": f"P{random.randint(100,999)}",
            "product_name": product_name,
            "category": category,
            "unit_price": unit_price,
            "quantity": quantity,
            "total_amount": total_amount,
            "city": random.choice(cities),
            "payment_method": random.choice(payment_methods)
            if event_type in ["purchase", "payment_failed"]
            else None,
            "search_query": None,
            "ingested_at": (
                event_time + timedelta(seconds=1)
            ).isoformat().replace("+00:00", "Z")
        }

        f.write(json.dumps(record) + "\n")

print("Created sample_events_1000.json with 1000 events")