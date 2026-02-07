#!/usr/bin/env python3
"""
Run the full analysis pipeline.
Generates data, cleans it, runs analysis, saves plots and recommendations.

Usage:
    python run_analysis.py              # generate data + analyze
    python run_analysis.py --skip-gen   # skip data generation, use existing CSVs
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_generator import generate_and_save, generate_sample
from src.cleaning import load_data, clean_merchants, clean_transactions, compute_merchant_metrics, segment_merchants
from src.analysis import (
    gmv_concentration, promo_impact_analysis, image_count_vs_sales,
    category_performance, monthly_trends, generate_recommendations,
)
from src.visualizations import generate_all_plots


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-gen", action="store_true", help="Skip data generation")
    args = parser.parse_args()

    print("=" * 60)
    print("  E-Commerce Merchant Performance Analysis")
    print("=" * 60)

    # 1. Generate or load data
    if not args.skip_gen:
        print("\n--- Generating data ---")
        generate_and_save()
        generate_sample()

    print("\n--- Loading data ---")
    merchants, transactions = load_data("data/merchants.csv", "data/transactions.csv")

    # 2. Clean
    print("\n--- Cleaning ---")
    merchants = clean_merchants(merchants)
    transactions = clean_transactions(transactions)

    # 3. Compute metrics and segment
    print("\n--- Computing metrics ---")
    metrics = compute_merchant_metrics(merchants, transactions)
    metrics = segment_merchants(metrics)

    # 4. Analysis
    print("\n--- Running analysis ---")

    concentration, pareto_df = gmv_concentration(metrics)
    print(f"\nGMV Concentration:")
    print(f"  Top 10% of merchants: {concentration['top_10pct_share']}% of GMV")
    print(f"  Top 20% of merchants: {concentration['top_20pct_share']}% of GMV")

    promo = promo_impact_analysis(transactions)
    print(f"\nPromo Impact:")
    print(promo.to_string(index=False))

    img_data = image_count_vs_sales(metrics)
    print(f"\nImage Count vs Sales:")
    print(img_data.to_string())

    cat_stats = category_performance(metrics)
    print(f"\nCategory Performance:")
    print(cat_stats[["total_gmv", "gmv_share_pct", "avg_return_rate"]].to_string())

    monthly = monthly_trends(transactions)
    print(f"\nMonthly Trends (last 3 months):")
    print(monthly.tail(3).to_string())

    # 5. Recommendations
    print("\n--- Recommendations ---")
    recs = generate_recommendations(metrics, transactions)
    for _, row in recs.iterrows():
        print(f"\n  [{row['priority']}] {row['lever']}")
        print(f"  Insight: {row['insight']}")
        print(f"  Action:  {row['action']}")

    # 6. Generate plots
    generate_all_plots(
        metrics, transactions, cat_stats, monthly, promo,
        img_data, pareto_df, concentration,
    )

    # 7. Save outputs
    os.makedirs("output", exist_ok=True)
    metrics.to_csv("output/merchant_metrics.csv", index=False)
    recs.to_csv("output/recommendations.csv", index=False)
    print(f"\nOutputs saved to output/")

    print("\n" + "=" * 60)
    print("  Done! Check plots/ and output/ for results.")
    print("  Run the dashboard: streamlit run src/dashboard.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
