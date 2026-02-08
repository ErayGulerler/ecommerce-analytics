"""Tests for data generation and cleaning pipeline."""
import pytest
import pandas as pd
import numpy as np

from src.data_generator import generate_merchants, generate_transactions
from src.cleaning import (
    clean_merchants, clean_transactions,
    compute_merchant_metrics, segment_merchants,
)


class TestDataGeneration:

    def test_merchants_shape(self):
        df = generate_merchants(n=50)
        assert len(df) == 50
        assert "merchant_id" in df.columns
        assert "category" in df.columns

    def test_merchants_unique_ids(self):
        df = generate_merchants(n=100)
        assert df["merchant_id"].is_unique

    def test_transactions_shape(self):
        merchants = generate_merchants(n=20)
        tx = generate_transactions(merchants, n=500)
        assert len(tx) == 500

    def test_transactions_reference_valid_merchants(self, merchants, transactions):
        valid_ids = set(merchants["merchant_id"])
        tx_ids = set(transactions["merchant_id"])
        assert tx_ids.issubset(valid_ids), "Transactions reference non-existent merchants"

    def test_amounts_are_positive(self, transactions):
        assert (transactions["amount"] > 0).all()

    def test_ratings_in_range(self, merchants):
        assert merchants["avg_rating"].between(1, 5).all()


class TestCleaning:

    def test_clean_merchants_removes_dupes(self):
        df = generate_merchants(n=10)
        # add a duplicate
        df = pd.concat([df, df.head(1)], ignore_index=True)
        cleaned = clean_merchants(df)
        assert cleaned["merchant_id"].is_unique

    def test_clean_transactions_adds_features(self, merchants, transactions):
        cleaned = clean_transactions(transactions)
        assert "has_promo" in cleaned.columns
        assert "month" in cleaned.columns
        assert "quarter" in cleaned.columns
        assert "is_weekend" in cleaned.columns

    def test_clean_transactions_no_nulls_in_amount(self, merchants, transactions):
        cleaned = clean_transactions(transactions)
        assert cleaned["amount"].isnull().sum() == 0

    def test_promo_flag_correct(self, merchants, transactions):
        cleaned = clean_transactions(transactions)
        promo_rows = cleaned[cleaned["promo_tag"] != "none"]
        assert promo_rows["has_promo"].all()

        no_promo = cleaned[cleaned["promo_tag"] == "none"]
        assert not no_promo["has_promo"].any()


class TestMetrics:

    def test_metrics_has_all_merchants(self, clean_data):
        m, t = clean_data
        metrics = compute_merchant_metrics(m, t)
        assert len(metrics) == len(m)

    def test_metrics_columns_exist(self, metrics):
        expected = ["total_sales", "total_orders", "return_rate",
                    "avg_order_value", "segment"]
        for col in expected:
            assert col in metrics.columns, f"Missing: {col}"

    def test_segment_values(self, metrics):
        valid_segments = {"Top Performer", "Growth", "At Risk"}
        actual = set(metrics["segment"].unique())
        assert actual.issubset(valid_segments)

    def test_return_rate_range(self, metrics):
        # return rate should be 0-100%
        assert (metrics["return_rate"] >= 0).all()
        assert (metrics["return_rate"] <= 100).all()

    def test_total_sales_non_negative(self, metrics):
        assert (metrics["total_sales"] >= 0).all()
