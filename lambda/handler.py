"""Lambda: clean CSV files uploaded to the input bucket and save them as JSON."""
import csv
import io
import json
import logging
import os
import posixpath
import urllib.parse
from datetime import datetime, timezone

import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")
sns = boto3.client("sns")

OUTPUT_BUCKET = os.environ.get("OUTPUT_BUCKET", "")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
REQUIRED_COLUMNS = [
    c.strip() for c in os.environ.get("REQUIRED_COLUMNS", "").split(",") if c.strip()
]




def normalise_header(name):
    """' Order ID ' -> 'order_id'"""
    return name.strip().lower().replace(" ", "_")


def clean_rows(csv_text, required_columns=()):
    """Normalise headers, trim values, drop empty and duplicate rows."""
    reader = csv.reader(io.StringIO(csv_text))
    try:
        header = next(reader)
    except StopIteration:
        raise ValueError("CSV file is empty")

    columns = [normalise_header(h) for h in header]
    missing = [c for c in required_columns if c not in columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    stats = {"rows_in": 0, "empty_removed": 0, "duplicates_removed": 0}
    seen = set()
    rows = []

    for row in reader:
        stats["rows_in"] += 1
        values = [v.strip() for v in row]

        if not any(values):
            stats["empty_removed"] += 1
            continue

        # pad short rows / cut long rows so they match the header
        values = (values + [""] * len(columns))[: len(columns)]

        key = tuple(values)
        if key in seen:
            stats["duplicates_removed"] += 1
            continue
        seen.add(key)
        rows.append(dict(zip(columns, values)))

    stats["rows_out"] = len(rows)
    return rows, stats






def build_output_key(input_key, now=None):
    """raw/sales.csv -> processed/2026-12-10/sales.json"""
    now = now or datetime.now(timezone.utc)
    name = posixpath.splitext(posixpath.basename(input_key))[0]
    return f"processed/{now:%Y-%m-%d}/{name}.json"


def notify(subject, message):
    if not SNS_TOPIC_ARN:
        logger.info("SNS_TOPIC_ARN not set, skipping notification")
        return
    sns.publish(TopicArn=SNS_TOPIC_ARN, Subject=subject[:100], Message=message)





def lambda_handler(event, context):
    results = []

    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        logger.info("Processing s3://%s/%s", bucket, key)

        try:
            obj = s3.get_object(Bucket=bucket, Key=key)
            text = obj["Body"].read().decode("utf-8-sig")
            rows, stats = clean_rows(text, REQUIRED_COLUMNS)

            output_key = build_output_key(key)
            s3.put_object(
                Bucket=OUTPUT_BUCKET,
                Key=output_key,
                Body=json.dumps(rows, indent=2).encode("utf-8"),
                ContentType="application/json",
            )
        except Exception as exc:
            logger.exception("Failed to process %s", key)
            notify(f"FAILED: {key}", f"Could not process s3://{bucket}/{key}\n\nError: {exc}")
            raise

        summary = (
            f"Processed s3://{bucket}/{key}\n"
            f"Output: s3://{OUTPUT_BUCKET}/{output_key}\n"
            f"Rows in: {stats['rows_in']}, rows out: {stats['rows_out']}, "
            f"empty removed: {stats['empty_removed']}, "
            f"duplicates removed: {stats['duplicates_removed']}"
        )
        logger.info(summary)
        notify(f"Processed: {key}", summary)
        results.append({"input": key, "output": output_key, **stats})

    return {"processed": results}