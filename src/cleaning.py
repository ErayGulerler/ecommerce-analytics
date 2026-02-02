"""
Data cleaning and preprocessing pipeline.
Takes raw merchant + transaction CSVs and prepares them for analysis.
"""
import pandas as pd
import numpy as np


def load_data(merchants_path, transactions_path):
    """Load both CSVs and do basic validation."""
    merchants = pd.read_csv(merchants_path)
    transactions = pd.read_csv(transactions_path, parse_dates=["date"])

    print(f"Loaded {len(merchants)} merchants, {len(transactions)} transactions")
    return merchants, transactions


def clean_merchants(df):
    """Clean merchant data."""
    df = df.copy()

    # drop exact duplicates
    before = len(df)
    df = df.drop_duplicates(subset=["merchant_id"])
    if len(df) < before:
        print(f"  Removed {before - len(df)} duplicate merchants")

    # fill missing ratings with median (shouldn't happen with generated data but good practice)
    if df["avg_rating"].isnull().any():
        median_rating = df["avg_rating"].median()
        df["avg_rating"] = df["avg_rating"].fillna(median_rating)
        print(f"  Filled {df['avg_rating'].isnull().sum()} missing ratings with {median_rating}")

    # cap response time at 72 hours - anything above is probably inactive
    df["response_time_hours"] = df["response_time_hours"].clip(upper=72)

    return df


def clean_transactions(df):
    """Clean transaction data."""
    df = df.copy()

    # drop rows with null amount
    nulls = df["amount"].isnull().sum()
    if nulls > 0:
        df = df.dropna(subset=["amount"])
        print(f"  Dropped {nulls} transactions with null amounts")

    # remove negative amounts (refunds would be separate in a real system)
    negs = (df["amount"] < 0).sum()
    if negs > 0:
        df = df[df["amount"] >= 0]
        print(f"  Removed {negs} negative amount transactions")

    # standardize promo tags
    df["promo_tag"] = df["promo_tag"].str.lower().str.strip()
    df["has_promo"] = df["promo_tag"] != "none"

    # extract date features
    df["month"] = df["date"].dt.month
    df["quarter"] = df["date"].dt.quarter
    df["day_of_week"] = df["date"].dt.day_name()
    df["is_weekend"] = df["date"].dt.dayofweek >= 5

    return df


def compute_merchant_metrics(merchants_df, transactions_df):
    """
    Compute per-merchant performance metrics.
    This is the main output used for segmentation and the dashboard.
    """
    # aggregate transaction data per merchant
    tx_agg = transactions_df.groupby("merchant_id").agg(
        total_sales=("amount", "sum"),
        total_orders=("transaction_id", "count"),
        avg_order_value=("amount", "mean"),
        total_returns=("is_returned", "sum"),
        avg_customer_rating=("customer_rating", "mean"),
        promo_orders=("has_promo", "sum"),
        unique_days_active=("date", "nunique"),
    ).reset_index()

    # compute derived metrics
    tx_agg["return_rate"] = (tx_agg["total_returns"] / tx_agg["total_orders"] * 100).round(2)
    tx_agg["promo_rate"] = (tx_agg["promo_orders"] / tx_agg["total_orders"] * 100).round(2)
    tx_agg["avg_order_value"] = tx_agg["avg_order_value"].round(2)
    tx_agg["avg_customer_rating"] = tx_agg["avg_customer_rating"].round(2)

    # merge with merchant info
    result = merchants_df.merge(tx_agg, on="merchant_id", how="left")

    # fill merchants with no transactions
    result["total_sales"] = result["total_sales"].fillna(0)
    result["total_orders"] = result["total_orders"].fillna(0)

    return result


def segment_merchants(metrics_df):
    """
    Segment merchants into performance tiers.
    Using a simple percentile-based approach:
      - Top: top 10% by total sales
      - Growth: 40th-90th percentile
      - At risk: bottom 40%

    Tried k-means clustering first but the percentile approach is easier
    to explain and the results were basically the same.
    """
    df = metrics_df.copy()

    p90 = df["total_sales"].quantile(0.90)
    p40 = df["total_sales"].quantile(0.40)

    conditions = [
        df["total_sales"] >= p90,
        df["total_sales"] >= p40,
        df["total_sales"] < p40,
    ]
    labels = ["Top Performer", "Growth", "At Risk"]
    df["segment"] = np.select(conditions, labels, default="Growth")

    # also flag merchants with high return rate as at risk regardless of sales
    # found that >15% return rate is a red flag
    high_return = (df["return_rate"] > 15) & (df["segment"] != "Top Performer")
    df.loc[high_return, "segment"] = "At Risk"

    print(f"\nMerchant segments:")
    print(df["segment"].value_counts())

    return df
