"""
beam_pipeline.py — Main Apache Beam streaming pipeline.

Local run (DirectRunner, reads from sample file):
    python beam_pipeline.py --runner=DirectRunner --local

Cloud run (DataflowRunner):
    python beam_pipeline.py \
        --runner=DataflowRunner \
        --project=YOUR_PROJECT \
        --region=asia-south1 \
        --staging_location=gs://YOUR_BUCKET/staging \
        --temp_location=gs://YOUR_BUCKET/temp \
        --streaming
"""
import argparse
import json
import logging
import os
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions, StandardOptions, GoogleCloudOptions
from apache_beam.transforms.window import FixedWindows
from apache_beam.transforms.trigger import AfterWatermark, AfterProcessingTime, AccumulationMode

from transforms.ecom_transforms import (
    ParseAndValidate, EnrichEvent, FormatForBQ,
    KeyByCategory, AggregateSales, format_aggregate_row,
)
from schemas.bq_schemas import RAW_EVENTS_SCHEMA, SALES_AGGREGATES_SCHEMA

logging.basicConfig(level=logging.INFO)


def build_pipeline(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--project",          default=os.getenv("GCP_PROJECT_ID", "your-project-id"))
    parser.add_argument("--region",           default="asia-south1")
    parser.add_argument("--input_topic",      default="ecom-events")
    parser.add_argument("--bq_dataset",       default="ecom_pipeline")
    parser.add_argument("--gcs_bucket",       default="your-bucket-name")
    parser.add_argument("--window_seconds",   type=int, default=60)
    parser.add_argument("--local",            action="store_true", help="Use local sample file")
    known_args, pipeline_args = parser.parse_known_args(argv)

    options = PipelineOptions(pipeline_args)
    options.view_as(StandardOptions).streaming = not known_args.local

    gcp_opts = options.view_as(GoogleCloudOptions)
    gcp_opts.project          = known_args.project
    gcp_opts.region           = known_args.region
    gcp_opts.staging_location = f"gs://{known_args.gcs_bucket}/staging"
    gcp_opts.temp_location    = f"gs://{known_args.gcs_bucket}/temp"

    topic_path   = f"projects/{known_args.project}/subscriptions/{known_args.input_topic}-sub"
    raw_table    = f"{known_args.project}:{known_args.bq_dataset}.raw_events"
    agg_table    = f"{known_args.project}:{known_args.bq_dataset}.sales_aggregates"
    dead_gcs     = f"gs://{known_args.gcs_bucket}/dead-letter/"

    with beam.Pipeline(options=options) as p:

        # ── Source ──────────────────────────────────────────────────────────
        if known_args.local:
            raw = (
                p
                | "Read local sample" >> beam.io.ReadFromText("../data/sample_events.json")
                | "Encode for parity" >> beam.Map(lambda x: x.encode("utf-8"))
            )
        else:
            raw = (
                p
                | "Read Pub/Sub" >> beam.io.ReadFromPubSub(subscription=topic_path)
            )

        # ── Parse & validate ─────────────────────────────────────────────────
        parsed = (
            raw
            | "Parse & validate" >> beam.ParDo(ParseAndValidate()).with_outputs("dead_letter", main="valid")
        )

        # ── Dead-letter to GCS ───────────────────────────────────────────────
        (
            parsed.dead_letter
            | "Format dead-letter" >> beam.Map(lambda x: json.dumps(x))
            | "Write dead-letter"  >> beam.io.WriteToText(dead_gcs + "errors", file_name_suffix=".json")
        )

        # ── Enrich ───────────────────────────────────────────────────────────
        enriched = parsed.valid | "Enrich" >> beam.ParDo(EnrichEvent())

        # ── Write raw events → BigQuery ──────────────────────────────────────
        (
            enriched
            | "Format for BQ"    >> beam.ParDo(FormatForBQ())
            | "Write raw events" >> beam.io.WriteToBigQuery(
                raw_table,
                schema=RAW_EVENTS_SCHEMA,
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
            )
        )

        # ── Window + aggregate → BigQuery ────────────────────────────────────
        (
            enriched
            | "Window"         >> beam.WindowInto(
                FixedWindows(known_args.window_seconds),
                trigger=AfterWatermark(late=AfterProcessingTime(30)),
                accumulation_mode=AccumulationMode.DISCARDING,
            )
            | "Key by category" >> beam.ParDo(KeyByCategory())
            | "Aggregate sales" >> beam.CombinePerKey(AggregateSales())
            | "Add window info" >> beam.Map(
                lambda elem, window=beam.DoFn.WindowParam: format_aggregate_row(elem, window)
            )
            | "Write aggregates" >> beam.io.WriteToBigQuery(
                agg_table,
                schema=SALES_AGGREGATES_SCHEMA,
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
            )
        )

    logging.info("Pipeline finished.")


if __name__ == "__main__":
    build_pipeline()
