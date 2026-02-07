"""
Streamlit dashboard for the merchant performance analytics.

Run with:
    streamlit run src/dashboard.py

Had to learn streamlit from scratch for this project.
It's way simpler than I expected - basically just python + st.write() everywhere.
Using plotly for interactive charts since streamlit supports it natively.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

# add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_generator import generate_merchants, generate_transactions
from src.cleaning import clean_merchants, clean_transactions, compute_merchant_metrics, segment_merchants
from src.analysis import (
    gmv_concentration, promo_impact_analysis, image_count_vs_sales,
    category_performance, monthly_trends, generate_recommendations,
)

st.set_page_config(
    page_title="Merchant Analytics",
    page_icon="📊",
    layout="wide",
)

st.title("📊 E-Commerce Merchant Performance Dashboard")
st.markdown("Analyzing merchant performance across the marketplace platform.")


@st.cache_data
def load_and_process():
    """Load and process data. Cached so it doesn't rerun on every interaction."""
    merchants = generate_merchants()
    transactions = generate_transactions(merchants)

    merchants = clean_merchants(merchants)
    transactions = clean_transactions(transactions)

    metrics = compute_merchant_metrics(merchants, transactions)
    metrics = segment_merchants(metrics)

    return merchants, transactions, metrics


merchants, transactions, metrics = load_and_process()

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filters")

selected_categories = st.sidebar.multiselect(
    "Categories",
    options=metrics["category"].unique().tolist(),
    default=metrics["category"].unique().tolist(),
)

selected_segments = st.sidebar.multiselect(
    "Segments",
    options=["Top Performer", "Growth", "At Risk"],
    default=["Top Performer", "Growth", "At Risk"],
)

# apply filters
filtered = metrics[
    (metrics["category"].isin(selected_categories)) &
    (metrics["segment"].isin(selected_segments))
]

# --- KPI CARDS ---
st.markdown("### Key Metrics")
col1, col2, col3, col4 = st.columns(4)

total_gmv = filtered["total_sales"].sum()
total_merchants = len(filtered)
avg_aov = filtered["avg_order_value"].mean()
avg_return = filtered["return_rate"].mean()

col1.metric("Total GMV", f"{total_gmv:,.0f} PLN")
col2.metric("Active Merchants", f"{total_merchants:,}")
col3.metric("Avg Order Value", f"{avg_aov:.2f} PLN")
col4.metric("Avg Return Rate", f"{avg_return:.1f}%")

st.divider()

# --- CHARTS ROW 1 ---
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("GMV by Category")
    cat_data = category_performance(filtered)
    fig = px.bar(
        cat_data.reset_index(),
        x="total_gmv", y="category",
        orientation="h",
        color="total_gmv",
        color_continuous_scale="Blues",
    )
    fig.update_layout(showlegend=False, height=400, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    st.subheader("Merchant Segments")
    seg_counts = filtered["segment"].value_counts().reset_index()
    seg_counts.columns = ["segment", "count"]
    fig = px.pie(seg_counts, values="count", names="segment",
                 color="segment",
                 color_discrete_map={
                     "Top Performer": "#4CAF50",
                     "Growth": "#FF9800",
                     "At Risk": "#F44336",
                 })
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

# --- CHARTS ROW 2 ---
st.subheader("Monthly Trends")
monthly = monthly_trends(
    transactions[transactions["merchant_id"].isin(filtered["merchant_id"])]
)
fig = go.Figure()
fig.add_trace(go.Bar(x=monthly.index, y=monthly["gmv"], name="GMV (PLN)", marker_color="#2196F3"))
fig.add_trace(go.Scatter(x=monthly.index, y=monthly["orders"], name="Orders",
                          yaxis="y2", marker_color="#FF5722", mode="lines+markers"))
fig.update_layout(
    yaxis=dict(title="GMV (PLN)"),
    yaxis2=dict(title="Orders", overlaying="y", side="right"),
    height=400,
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
)
st.plotly_chart(fig, use_container_width=True)

# --- IMAGE ANALYSIS ---
chart_col3, chart_col4 = st.columns(2)

with chart_col3:
    st.subheader("Product Images vs Sales")
    img_data = image_count_vs_sales(filtered).reset_index()
    fig = px.bar(img_data, x="avg_product_images", y="avg_sales",
                 color="sales_lift_pct",
                 color_continuous_scale="Greens",
                 labels={"avg_sales": "Avg Sales (PLN)", "avg_product_images": "Avg Images"})
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with chart_col4:
    st.subheader("Promo Impact")
    promo_data = promo_impact_analysis(
        transactions[transactions["merchant_id"].isin(filtered["merchant_id"])]
    )
    st.dataframe(promo_data, use_container_width=True, hide_index=True)

# --- RECOMMENDATIONS ---
st.divider()
st.subheader("📋 Recommendations")
recs = generate_recommendations(filtered, transactions)
for _, row in recs.iterrows():
    priority_color = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(row["priority"], "⚪")
    st.markdown(f"""
    {priority_color} **{row['lever']}** ({row['priority']})
    - *Insight:* {row['insight']}
    - *Action:* {row['action']}
    """)

# --- MERCHANT TABLE ---
st.divider()
st.subheader("Merchant Scorecards")
display_cols = ["merchant_id", "merchant_name", "category", "city", "segment",
                "total_sales", "total_orders", "avg_order_value", "return_rate",
                "avg_customer_rating", "avg_product_images"]
st.dataframe(
    filtered[display_cols].sort_values("total_sales", ascending=False),
    use_container_width=True,
    hide_index=True,
)

st.caption("Data is synthetically generated for demonstration purposes.")
