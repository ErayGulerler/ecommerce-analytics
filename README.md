# E-Commerce Merchant Analytics

Data analytics project analyzing merchant performance on a simulated e-commerce marketplace. Think Allegro or Amazon seller analytics — segmenting merchants, finding growth levers, and building an interactive dashboard.

Built this to practice the full data analysis workflow: data cleaning → SQL-style analysis → visualization → actionable recommendations.

## Key Findings

- **Top 18% of merchants generate ~64% of GMV** — classic pareto distribution. Platform growth depends heavily on keeping these merchants happy.
- **Merchants with 5+ product images** see significantly higher average sales vs those with 1-2 images. Easiest optimization lever.
- **Fashion and Toys** have the highest return rates (~18%), dragging down margins for those categories.
- **Promotions** increase order volume but with lower AOV — need to A/B test promo formats to optimize for margin not just revenue.

## Tech Stack

- Python 3.11
- pandas / numpy (data pipeline)
- matplotlib / seaborn (static plots)
- Streamlit + Plotly (interactive dashboard)
- pytest (testing)
- GitHub Actions CI

## Project Structure

```
ecommerce-analytics/
├── src/
│   ├── data_generator.py   # Synthetic data generation
│   ├── cleaning.py         # Data cleaning & merchant metrics
│   ├── analysis.py         # SQL-style analysis functions
│   ├── visualizations.py   # matplotlib/seaborn charts
│   └── dashboard.py        # Streamlit interactive dashboard
├── tests/
│   ├── test_data.py        # Data pipeline tests
│   └── test_analysis.py    # Analysis function tests
├── data/
│   └── sample_data.csv     # Small sample (full data is generated)
├── plots/                  # Generated charts
├── run_analysis.py         # Main analysis script
├── requirements.txt
└── .github/workflows/ci.yml
```

## Setup

```bash
git clone https://github.com/ErayGulerler/ecommerce-analytics.git
cd ecommerce-analytics
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

### Run the full analysis pipeline
```bash
python run_analysis.py
```
This generates the data, runs all analyses, and saves plots to `plots/` and metrics to `output/`.

### Launch the interactive dashboard
```bash
streamlit run src/dashboard.py
```
Opens a browser with filterable charts, merchant scorecards, and recommendations.

### Run tests
```bash
pytest tests/ -v
```

## Dashboard Preview

The Streamlit dashboard includes:
- KPI cards (total GMV, active merchants, avg order value, return rate)
- GMV by category breakdown
- Merchant segment distribution (Top / Growth / At Risk)
- Monthly GMV and order trends
- Product image count vs sales correlation
- Promotional impact analysis
- Filterable merchant scorecard table
- Auto-generated recommendations

## Analysis Highlights

### GMV Concentration
Top 10% of merchants drive the majority of platform revenue. Losing even one top performer would significantly impact total GMV.

### Product Image Optimization
Clear correlation between listing image count and sales performance. Merchants with 5+ images outperform those with 1-2 images — this is the lowest-hanging fruit for the platform to push.

### Merchant Segmentation
Simple percentile-based segmentation into three tiers:
- **Top Performer** — top 10% by sales
- **Growth** — 40th-90th percentile
- **At Risk** — bottom 40% or high return rate (>15%)

Tried k-means but the percentile approach gives almost identical results and is much easier to explain to stakeholders.

## Things I'd improve

- [ ] Connect to a real database instead of CSV files
- [ ] Add cohort analysis (merchant retention over time)
- [ ] Competitive landscape scraping (Allegro, Zalando)
- [ ] Email report generation (auto-send weekly PDF)
- [ ] Time series forecasting for GMV
- [ ] Customer-level analysis (repeat purchase rate)

## License

MIT
