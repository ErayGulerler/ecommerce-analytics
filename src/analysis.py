"""
Core analysis functions.
These mimic the kind of SQL queries you'd run on a real data warehouse,
but done in pandas since we don't have a db set up.

Key questions this answers:
1. Which merchants drive the most GMV?
2. How do promotions affect conversion?
3. What product images count correlates with sales?
4. Which categories are growing/declining?
5. What does the revenue distribution look like?
"""
import pandas as pd
import numpy as np


def gmv_concentration(metrics_df):
    """
    Analyze GMV (Gross Merchandise Value) concentration.
    Classic pareto analysis - how much do the top X% of merchants contribute?
    """
    df = metrics_df.sort_values("total_sales", ascending=False).copy()
    df["cumulative_gmv"] = df["total_sales"].cumsum()
    df["cumulative_gmv_pct"] = (df["cumulative_gmv"] / df["total_sales"].sum() * 100).round(2)
    df["merchant_rank_pct"] = (np.arange(1, len(df) + 1) / len(df) * 100).round(2)

    # find exact concentration numbers
    total_gmv = df["total_sales"].sum()
    top_10_gmv = df.head(int(len(df) * 0.1))["total_sales"].sum()
    top_20_gmv = df.head(int(len(df) * 0.2))["total_sales"].sum()

    concentration = {
        "total_gmv": round(total_gmv, 2),
        "top_10pct_gmv": round(top_10_gmv, 2),
        "top_10pct_share": round(top_10_gmv / total_gmv * 100, 1),
        "top_20pct_gmv": round(top_20_gmv, 2),
        "top_20pct_share": round(top_20_gmv / total_gmv * 100, 1),
    }

    return concentration, df


def promo_impact_analysis(transactions_df):
    """
    Compare metrics for promo vs non-promo transactions.
    Want to know: do promos actually increase AOV or just cannibalize margin?
    """
    promo = transactions_df[transactions_df["has_promo"] == True]
    no_promo = transactions_df[transactions_df["has_promo"] == False]

    comparison = pd.DataFrame({
        "metric": ["avg_order_value", "return_rate", "avg_rating", "order_count"],
        "with_promo": [
            round(promo["amount"].mean(), 2),
            round(promo["is_returned"].mean() * 100, 2),
            round(promo["customer_rating"].mean(), 2),
            len(promo),
        ],
        "without_promo": [
            round(no_promo["amount"].mean(), 2),
            round(no_promo["is_returned"].mean() * 100, 2),
            round(no_promo["customer_rating"].mean(), 2),
            len(no_promo),
        ],
    })

    comparison["difference_pct"] = (
        (comparison["with_promo"] - comparison["without_promo"])
        / comparison["without_promo"] * 100
    ).round(2)

    return comparison


def image_count_vs_sales(metrics_df):
    """
    Analyze correlation between product image count and conversion metrics.
    Hypothesis: more images = higher sales (from reading e-commerce research papers)
    """
    grouped = metrics_df.groupby("avg_product_images").agg(
        avg_sales=("total_sales", "mean"),
        avg_orders=("total_orders", "mean"),
        avg_rating=("avg_customer_rating", "mean"),
        merchant_count=("merchant_id", "count"),
    ).round(2)

    # calculate the "lift" vs merchants with just 1-2 images
    baseline_sales = grouped.loc[grouped.index <= 2, "avg_sales"].mean()
    grouped["sales_lift_pct"] = ((grouped["avg_sales"] - baseline_sales) / baseline_sales * 100).round(1)

    return grouped


def category_performance(metrics_df):
    """Breakdown by product category."""
    cat_stats = metrics_df.groupby("category").agg(
        total_gmv=("total_sales", "sum"),
        merchant_count=("merchant_id", "count"),
        avg_merchant_sales=("total_sales", "mean"),
        avg_return_rate=("return_rate", "mean"),
        avg_rating=("avg_customer_rating", "mean"),
    ).round(2)

    cat_stats["gmv_share_pct"] = (cat_stats["total_gmv"] / cat_stats["total_gmv"].sum() * 100).round(1)
    cat_stats = cat_stats.sort_values("total_gmv", ascending=False)

    return cat_stats


def monthly_trends(transactions_df):
    """Monthly GMV and order count trends."""
    monthly = transactions_df.groupby(transactions_df["date"].dt.to_period("M")).agg(
        gmv=("amount", "sum"),
        orders=("transaction_id", "count"),
        avg_order_value=("amount", "mean"),
        return_rate=("is_returned", "mean"),
    ).round(2)

    monthly["return_rate"] = (monthly["return_rate"] * 100).round(2)
    monthly.index = monthly.index.astype(str)

    # month-over-month growth
    monthly["gmv_growth_pct"] = monthly["gmv"].pct_change().round(4) * 100

    return monthly


def generate_recommendations(metrics_df, transactions_df):
    """
    Generate actionable recommendations based on the analysis.
    This is the "so what" section - what should the platform actually do.
    """
    recommendations = []

    # 1. Image quality
    img_data = image_count_vs_sales(metrics_df)
    high_img_lift = img_data.loc[img_data.index >= 5, "sales_lift_pct"].mean()
    low_img_merchants = len(metrics_df[metrics_df["avg_product_images"] <= 2])

    recommendations.append({
        "priority": "HIGH",
        "lever": "Product Image Quality",
        "insight": f"Merchants with 5+ images see {high_img_lift:.0f}% higher avg sales",
        "action": f"Run image optimization campaign targeting {low_img_merchants} merchants with <=2 images",
    })

    # 2. Return rate outliers
    high_return = metrics_df[metrics_df["return_rate"] > 15]
    recommendations.append({
        "priority": "HIGH",
        "lever": "Return Rate Reduction",
        "insight": f"{len(high_return)} merchants have >15% return rate",
        "action": "Investigate product quality and listing accuracy for high-return merchants",
    })

    # 3. Promo effectiveness
    promo_data = promo_impact_analysis(transactions_df)
    aov_diff = promo_data[promo_data["metric"] == "avg_order_value"]["difference_pct"].values[0]
    recommendations.append({
        "priority": "MEDIUM",
        "lever": "Promotional Strategy",
        "insight": f"Promo transactions have {aov_diff:+.1f}% different AOV vs non-promo",
        "action": "A/B test promotional formats to optimize for margin, not just volume",
    })

    return pd.DataFrame(recommendations)
