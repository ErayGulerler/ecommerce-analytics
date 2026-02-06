"""
Visualization functions for the analysis.
Generates static plots saved to the plots/ directory.
The Streamlit dashboard uses plotly instead (interactive) but these
are useful for the README and the recommendations memo.
"""
import os
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# seaborn style setup - darkgrid looks clean for data analysis
sns.set_theme(style="whitegrid", palette="Set2")
PLOTS_DIR = "plots"


def ensure_plots_dir():
    os.makedirs(PLOTS_DIR, exist_ok=True)


def plot_gmv_concentration(pareto_df, concentration_stats):
    """Pareto chart showing GMV concentration."""
    ensure_plots_dir()

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(pareto_df["merchant_rank_pct"], pareto_df["cumulative_gmv_pct"],
            color="#2196F3", linewidth=2)
    ax.fill_between(pareto_df["merchant_rank_pct"], pareto_df["cumulative_gmv_pct"],
                     alpha=0.15, color="#2196F3")

    # add reference lines
    ax.axhline(y=80, color="gray", linestyle="--", alpha=0.5, label="80% GMV")
    ax.axvline(x=20, color="gray", linestyle="--", alpha=0.5, label="20% merchants")

    top10_share = concentration_stats["top_10pct_share"]
    ax.annotate(f"Top 10% = {top10_share:.0f}% of GMV",
                xy=(10, top10_share), fontsize=11,
                arrowprops=dict(arrowstyle="->"), xytext=(30, top10_share - 15))

    ax.set_xlabel("Merchants (cumulative %)")
    ax.set_ylabel("GMV (cumulative %)")
    ax.set_title("GMV Concentration — Pareto Analysis")
    ax.legend()

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "gmv_concentration.png"), dpi=150)
    plt.close()


def plot_category_breakdown(category_stats):
    """Horizontal bar chart of GMV by category."""
    ensure_plots_dir()

    fig, ax = plt.subplots(figsize=(10, 6))

    # sort for visual clarity
    data = category_stats.sort_values("total_gmv", ascending=True)
    colors = sns.color_palette("Set2", len(data))

    ax.barh(data.index, data["total_gmv"] / 1000, color=colors)
    ax.set_xlabel("Total GMV (tys. PLN)")
    ax.set_title("GMV by Category")

    # add value labels
    for i, (val, name) in enumerate(zip(data["total_gmv"], data.index)):
        share = data.loc[name, "gmv_share_pct"]
        ax.text(val / 1000 + 5, i, f"{share}%", va="center", fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "category_gmv.png"), dpi=150)
    plt.close()


def plot_monthly_trends(monthly_df):
    """Dual-axis chart: GMV bars + order count line."""
    ensure_plots_dir()

    fig, ax1 = plt.subplots(figsize=(12, 6))

    months = range(len(monthly_df))
    labels = monthly_df.index.tolist()

    # GMV as bars
    ax1.bar(months, monthly_df["gmv"] / 1000, color="#2196F3", alpha=0.7, label="GMV (tys. PLN)")
    ax1.set_ylabel("GMV (tys. PLN)", color="#2196F3")
    ax1.set_xticks(months)
    ax1.set_xticklabels(labels, rotation=45, ha="right")

    # orders as line on secondary axis
    ax2 = ax1.twinx()
    ax2.plot(months, monthly_df["orders"], color="#FF5722", marker="o", linewidth=2, label="Orders")
    ax2.set_ylabel("Order Count", color="#FF5722")

    ax1.set_title("Monthly GMV and Order Trends (2024)")

    # combined legend - this was annoying to figure out
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "monthly_trends.png"), dpi=150)
    plt.close()


def plot_promo_impact(promo_comparison):
    """Side-by-side comparison of promo vs no-promo metrics."""
    ensure_plots_dir()

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))

    metrics = ["avg_order_value", "return_rate", "avg_rating"]
    titles = ["Avg Order Value (PLN)", "Return Rate (%)", "Avg Customer Rating"]

    for ax, metric, title in zip(axes, metrics, titles):
        row = promo_comparison[promo_comparison["metric"] == metric]
        vals = [row["with_promo"].values[0], row["without_promo"].values[0]]
        bars = ax.bar(["With Promo", "No Promo"], vals,
                       color=["#FF9800", "#607D8B"], width=0.5)
        ax.set_title(title)

        # add value labels on bars
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01 * max(vals),
                    f"{val:.1f}", ha="center", va="bottom", fontsize=10)

    plt.suptitle("Promotional Impact Analysis", fontsize=14, y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "promo_impact.png"), dpi=150, bbox_inches="tight")
    plt.close()


def plot_image_vs_sales(image_data):
    """Scatter-ish chart showing image count correlation with sales."""
    ensure_plots_dir()

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(image_data.index, image_data["avg_sales"] / 1000,
           color="#4CAF50", alpha=0.8)
    ax.set_xlabel("Average Product Images per Listing")
    ax.set_ylabel("Avg Merchant Sales (tys. PLN)")
    ax.set_title("Product Image Count vs Average Sales")

    # add lift annotation for 5+ images
    for idx in image_data.index:
        lift = image_data.loc[idx, "sales_lift_pct"]
        if lift > 0:
            ax.text(idx, image_data.loc[idx, "avg_sales"] / 1000,
                    f"+{lift:.0f}%", ha="center", va="bottom", fontsize=8, color="green")

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "image_vs_sales.png"), dpi=150)
    plt.close()


def plot_segment_distribution(metrics_df):
    """Pie chart of merchant segments."""
    ensure_plots_dir()

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # by count
    seg_counts = metrics_df["segment"].value_counts()
    colors = {"Top Performer": "#4CAF50", "Growth": "#FF9800", "At Risk": "#F44336"}
    axes[0].pie(seg_counts.values,
                labels=seg_counts.index,
                colors=[colors.get(s, "gray") for s in seg_counts.index],
                autopct="%1.0f%%", startangle=90)
    axes[0].set_title("Merchants by Segment (Count)")

    # by GMV
    seg_gmv = metrics_df.groupby("segment")["total_sales"].sum()
    axes[1].pie(seg_gmv.values,
                labels=seg_gmv.index,
                colors=[colors.get(s, "gray") for s in seg_gmv.index],
                autopct="%1.0f%%", startangle=90)
    axes[1].set_title("GMV by Segment")

    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "segments.png"), dpi=150)
    plt.close()


def generate_all_plots(metrics_df, transactions_df, category_stats,
                        monthly_stats, promo_comparison, image_data,
                        pareto_df, concentration_stats):
    """Run all plot functions. Called from the main analysis script."""
    print("Generating plots...")
    plot_gmv_concentration(pareto_df, concentration_stats)
    plot_category_breakdown(category_stats)
    plot_monthly_trends(monthly_stats)
    plot_promo_impact(promo_comparison)
    plot_image_vs_sales(image_data)
    plot_segment_distribution(metrics_df)
    print(f"All plots saved to {PLOTS_DIR}/")
