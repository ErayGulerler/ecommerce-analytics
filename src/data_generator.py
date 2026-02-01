"""
Generate synthetic e-commerce marketplace data.
Simulates a dataset of merchant transactions on a platform like Allegro or Amazon.

I'm generating this because I couldn't find a good public dataset that had
merchant-level metrics + product categories + promotional data all together.
The structure is based on what I saw in Kaggle e-commerce datasets but with
more columns relevant to merchant performance analysis.
"""
import os
import numpy as np
import pandas as pd

SEED = 42
N_MERCHANTS = 200
N_TRANSACTIONS = 75000

# realistic Polish e-commerce categories
CATEGORIES = [
    "Elektronika", "Moda", "Dom i Ogrod", "Zdrowie i Uroda",
    "Sport", "Motoryzacja", "Ksiazki", "Zabawki",
    "AGD", "Spozywcze",
]

CITIES = [
    "Warszawa", "Krakow", "Wroclaw", "Poznan", "Gdansk",
    "Lodz", "Katowice", "Szczecin", "Lublin", "Bialystok",
]


def generate_merchants(n=N_MERCHANTS):
    """Generate merchant profiles."""
    rng = np.random.RandomState(SEED)

    merchants = pd.DataFrame({
        "merchant_id": [f"M{str(i).zfill(4)}" for i in range(1, n + 1)],
        "merchant_name": [f"Sklep_{i}" for i in range(1, n + 1)],
        "city": rng.choice(CITIES, n),
        "category": rng.choice(CATEGORIES, n),
        "join_date": pd.date_range("2023-01-01", periods=n, freq="2D"),
        "avg_product_images": rng.choice([1, 2, 3, 4, 5, 6, 7, 8], n,
                                          p=[0.05, 0.1, 0.15, 0.2, 0.2, 0.15, 0.1, 0.05]),
        "avg_rating": np.round(rng.uniform(2.5, 5.0, n), 1),
        "response_time_hours": np.round(rng.exponential(12, n), 1),
        "is_premium": rng.choice([True, False], n, p=[0.15, 0.85]),
    })

    return merchants


def generate_transactions(merchants_df, n=N_TRANSACTIONS):
    """Generate transaction-level data for all merchants."""
    rng = np.random.RandomState(SEED + 1)

    merchant_ids = merchants_df["merchant_id"].values
    categories = merchants_df.set_index("merchant_id")["category"].to_dict()

    # weight towards top merchants (pareto-ish distribution)
    # top 20% of merchants get ~60% of transactions
    weights = np.exp(rng.normal(0, 1.5, len(merchant_ids)))
    weights = weights / weights.sum()

    selected_merchants = rng.choice(merchant_ids, n, p=weights)

    # generate dates spread over 2024
    dates = pd.date_range("2024-01-01", "2024-12-31", periods=n)
    dates = dates + pd.to_timedelta(rng.randint(-2, 3, n), unit="D")  # add some noise
    dates = dates.sort_values()

    # amounts depend on category
    amounts = []
    for m_id in selected_merchants:
        cat = categories[m_id]
        if cat in ["Elektronika", "AGD", "Motoryzacja"]:
            amounts.append(rng.exponential(350))
        elif cat in ["Moda", "Zdrowie i Uroda", "Sport"]:
            amounts.append(rng.exponential(120))
        else:
            amounts.append(rng.exponential(80))

    amounts = np.array(amounts)
    amounts = np.clip(amounts, 5, 5000)  # cap outliers

    promo_tags = rng.choice(
        ["none", "seasonal_sale", "flash_deal", "coupon", "bundle"],
        n,
        p=[0.55, 0.15, 0.1, 0.12, 0.08]
    )

    # return rate: higher for some categories
    return_rates = []
    for m_id in selected_merchants:
        cat = categories[m_id]
        if cat in ["Moda", "Zabawki"]:
            return_rates.append(rng.choice([0, 1], p=[0.82, 0.18]))
        else:
            return_rates.append(rng.choice([0, 1], p=[0.93, 0.07]))

    transactions = pd.DataFrame({
        "transaction_id": [f"T{str(i).zfill(6)}" for i in range(1, n + 1)],
        "merchant_id": selected_merchants,
        "date": dates[:n],
        "amount": np.round(amounts, 2),
        "quantity": rng.choice([1, 1, 1, 2, 2, 3], n),  # most orders are 1 item
        "promo_tag": promo_tags,
        "is_returned": return_rates,
        "customer_rating": rng.choice([1, 2, 3, 4, 4, 5, 5, 5], n),
        "payment_method": rng.choice(["card", "blik", "transfer", "cod"], n,
                                      p=[0.4, 0.35, 0.15, 0.1]),
    })

    return transactions


def generate_and_save(output_dir="data"):
    """Generate full dataset and save to CSV."""
    os.makedirs(output_dir, exist_ok=True)

    print("Generating merchants...")
    merchants = generate_merchants()

    print("Generating transactions...")
    transactions = generate_transactions(merchants)

    merchants_path = os.path.join(output_dir, "merchants.csv")
    transactions_path = os.path.join(output_dir, "transactions.csv")

    merchants.to_csv(merchants_path, index=False)
    transactions.to_csv(transactions_path, index=False)

    print(f"Saved {len(merchants)} merchants to {merchants_path}")
    print(f"Saved {len(transactions)} transactions to {transactions_path}")

    return merchants, transactions


# also save a small sample for the repo so people can see the data structure
def generate_sample(output_dir="data"):
    """Small sample that gets committed to git (full dataset is gitignored)."""
    merchants = generate_merchants(n=20)
    transactions = generate_transactions(merchants, n=500)

    sample_path = os.path.join(output_dir, "sample_data.csv")
    merged = transactions.merge(merchants[["merchant_id", "category", "city", "avg_rating"]],
                                 on="merchant_id")
    merged.head(500).to_csv(sample_path, index=False)
    print(f"Saved sample to {sample_path}")

    return sample_path


if __name__ == "__main__":
    generate_and_save()
    generate_sample()
