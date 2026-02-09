"""Tests for the analysis module."""
import pytest
import pandas as pd

from src.analysis import (
    gmv_concentration, promo_impact_analysis, image_count_vs_sales,
    category_performance, monthly_trends, generate_recommendations,
)
from src.cleaning import clean_transactions


class TestGMVConcentration:

    def test_returns_stats_and_df(self, metrics):
        stats, df = gmv_concentration(metrics)
        assert isinstance(stats, dict)
        assert isinstance(df, pd.DataFrame)
        assert "top_10pct_share" in stats
        assert "top_20pct_share" in stats

    def test_cumulative_reaches_100(self, metrics):
        _, df = gmv_concentration(metrics)
        # last row should be ~100%
        assert df["cumulative_gmv_pct"].iloc[-1] == pytest.approx(100, abs=0.1)

    def test_top_share_less_than_100(self, metrics):
        stats, _ = gmv_concentration(metrics)
        assert stats["top_10pct_share"] <= 100
        assert stats["top_20pct_share"] <= 100


class TestPromoImpact:

    def test_returns_comparison_df(self, clean_data):
        _, transactions = clean_data
        result = promo_impact_analysis(transactions)
        assert isinstance(result, pd.DataFrame)
        assert "with_promo" in result.columns
        assert "without_promo" in result.columns

    def test_has_key_metrics(self, clean_data):
        _, transactions = clean_data
        result = promo_impact_analysis(transactions)
        metrics = result["metric"].tolist()
        assert "avg_order_value" in metrics
        assert "return_rate" in metrics


class TestCategoryPerformance:

    def test_returns_all_categories(self, metrics):
        result = category_performance(metrics)
        # should have all categories that appear in the data
        assert len(result) > 0
        assert "total_gmv" in result.columns

    def test_gmv_shares_sum_to_100(self, metrics):
        result = category_performance(metrics)
        assert result["gmv_share_pct"].sum() == pytest.approx(100, abs=0.5)


class TestMonthlyTrends:

    def test_returns_monthly_data(self, clean_data):
        _, transactions = clean_data
        result = monthly_trends(transactions)
        assert len(result) > 0
        assert "gmv" in result.columns
        assert "orders" in result.columns

    def test_gmv_positive(self, clean_data):
        _, transactions = clean_data
        result = monthly_trends(transactions)
        assert (result["gmv"] > 0).all()


class TestRecommendations:

    def test_returns_recommendations(self, metrics, clean_data):
        _, transactions = clean_data
        recs = generate_recommendations(metrics, transactions)
        assert isinstance(recs, pd.DataFrame)
        assert len(recs) > 0
        assert "priority" in recs.columns
        assert "action" in recs.columns

    @pytest.mark.skip(reason="haven't implemented competitive analysis yet")
    def test_competitive_recommendations(self):
        # TODO: add competitive landscape comparison
        pass
