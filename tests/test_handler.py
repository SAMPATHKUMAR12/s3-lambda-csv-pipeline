import os
import sys
from datetime import datetime, timezone

import pytest

os.environ.setdefault("AWS_DEFAULT_REGION", "eu-central-1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lambda"))

import handler  # noqa: E402

REQUIRED = ["order_id", "product", "quantity"]


def test_cleans_headers_empty_rows_and_duplicates():
    csv_text = " Order ID ,Product,Quantity\n1, Apple ,3\n\n1,Apple,3\n2,Banana,5\n"
    rows, stats = handler.clean_rows(csv_text, REQUIRED)

    assert rows == [
        {"order_id": "1", "product": "Apple", "quantity": "3"},
        {"order_id": "2", "product": "Banana", "quantity": "5"},
    ]
    assert stats == {"rows_in": 4, "empty_removed": 1, "duplicates_removed": 1, "rows_out": 2}


def test_missing_required_column_raises():
    with pytest.raises(ValueError, match="order_id"):
        handler.clean_rows("product,quantity\nApple,3\n", REQUIRED)


def test_empty_file_raises():
    with pytest.raises(ValueError, match="empty"):
        handler.clean_rows("", REQUIRED)


def test_build_output_key():
    now = datetime(2026, 12, 10, tzinfo=timezone.utc)
    assert handler.build_output_key("raw/sales.csv", now) == "processed/2026-12-10/sales.json"