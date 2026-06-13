"""
Custom Apache Beam PTransforms for the e-commerce pipeline.
"""
import json
import logging
from datetime import datetime, timezone
import apache_beam as beam


class ParseAndValidate(beam.DoFn):
    """Parse raw Pub/Sub message bytes → dict. Dead-letter invalid messages."""

    REQUIRED_FIELDS = {"event_type", "user_id", "product_id", "timestamp", "total_amount"}

    def process(self, element):
        try:
            data = json.loads(element.decode("utf-8"))
            missing = self.REQUIRED_FIELDS - data.keys()
            if missing:
                yield beam.pvalue.TaggedOutput("dead_letter", {
                    "raw": element.decode("utf-8"),
                    "error": f"Missing fields: {missing}",
                })
                return
            data["ingested_at"] = datetime.now(timezone.utc).isoformat()
            yield data
        except Exception as e:
            yield beam.pvalue.TaggedOutput("dead_letter", {
                "raw": element.decode("utf-8") if isinstance(element, bytes) else str(element),
                "error": str(e),
            })


class EnrichEvent(beam.DoFn):
    """Add derived fields: is_purchase, revenue_tier, etc."""

    def process(self, element):
        element["is_purchase"]     = element["event_type"] == "purchase"
        element["is_payment_fail"] = element["event_type"] == "payment_failed"
        amount = element.get("total_amount", 0)
        if amount >= 100:
            element["revenue_tier"] = "high"
        elif amount >= 50:
            element["revenue_tier"] = "medium"
        else:
            element["revenue_tier"] = "low"
        yield element


class FormatForBQ(beam.DoFn):
    """Strip extra derived fields, keep only what BQ schema expects."""

    KEEP = {
        "event_id", "event_type", "timestamp", "session_id", "user_id",
        "product_id", "product_name", "category", "unit_price", "quantity",
        "total_amount", "city", "payment_method", "search_query", "ingested_at",
    }

    def process(self, element):
        yield {k: v for k, v in element.items() if k in self.KEEP}


class KeyByCategory(beam.DoFn):
    """Emit (category, event) for windowed aggregation."""
    def process(self, element):
        yield (element.get("category", "unknown"), element)


class AggregateSales(beam.CombineFn):
    """Accumulate per-category sales stats inside a window."""

    def create_accumulator(self):
        return {"orders": 0, "revenue": 0.0, "users": set()}

    def add_input(self, acc, element):
        if element.get("is_purchase"):
            acc["orders"]  += 1
            acc["revenue"] += element.get("total_amount", 0)
            acc["users"].add(element.get("user_id"))
        return acc

    def merge_accumulators(self, accumulators):
        merged = self.create_accumulator()
        for acc in accumulators:
            merged["orders"]  += acc["orders"]
            merged["revenue"] += acc["revenue"]
            merged["users"]   |= acc["users"]
        return merged

    def extract_output(self, acc):
        orders = acc["orders"]
        return {
            "total_orders":    orders,
            "total_revenue":   round(acc["revenue"], 2),
            "avg_order_value": round(acc["revenue"] / orders, 2) if orders else 0,
            "unique_users":    len(acc["users"]),
        }


def format_aggregate_row(element, window):
    """Convert (category, stats) + window → BQ row."""
    category, stats = element
    return {
        "window_start":    window.start.to_utc_datetime().isoformat(),
        "window_end":      window.end.to_utc_datetime().isoformat(),
        "category":        category,
        **stats,
    }
