"""Synthesize a realistic retail sales dataset and write it to CSV.

The generator is fully deterministic (fixed seed) so the analysis and tests are
reproducible. Run directly:

    python generate_data.py
"""

from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

SEED = 42
N_ROWS = 5000

REGIONS = ["North", "South", "East", "West"]
CATEGORIES = ["Electronics", "Home", "Clothing", "Sports", "Grocery"]
CHANNELS = ["Online", "In-Store"]

# Relative demand weight and typical unit price per category.
CATEGORY_PRICE = {
    "Electronics": 220.0,
    "Home": 60.0,
    "Clothing": 45.0,
    "Sports": 80.0,
    "Grocery": 15.0,
}


def build_dataset(n_rows: int = N_ROWS, seed: int = SEED) -> pd.DataFrame:
    """Return a synthetic sales DataFrame with ``n_rows`` transactions."""
    rng = np.random.default_rng(seed)

    dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(
        rng.integers(0, 365, size=n_rows), unit="D"
    )
    region = rng.choice(REGIONS, size=n_rows, p=[0.3, 0.25, 0.25, 0.2])
    category = rng.choice(
        CATEGORIES, size=n_rows, p=[0.2, 0.25, 0.25, 0.15, 0.15]
    )
    channel = rng.choice(CHANNELS, size=n_rows, p=[0.55, 0.45])

    base_price = np.array([CATEGORY_PRICE[c] for c in category])
    # Log-normal noise gives a right-skewed, realistic price distribution.
    unit_price = np.round(base_price * rng.lognormal(0.0, 0.25, n_rows), 2)
    quantity = rng.integers(1, 8, size=n_rows)

    # Online orders get occasional promo discounts; seasonal Q4 uplift.
    month = pd.DatetimeIndex(dates).month
    seasonal = np.where(month >= 10, 1.15, 1.0)
    discount = np.where(
        channel == "Online", rng.choice([0.0, 0.1, 0.2], n_rows, p=[0.7, 0.2, 0.1]), 0.0
    )

    revenue = np.round(unit_price * quantity * seasonal * (1 - discount), 2)

    df = pd.DataFrame(
        {
            "order_date": dates,
            "region": region,
            "category": category,
            "channel": channel,
            "quantity": quantity,
            "unit_price": unit_price,
            "discount": discount,
            "revenue": revenue,
        }
    )
    return df.sort_values("order_date").reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the sales dataset.")
    parser.add_argument(
        "--out",
        default=os.path.join(os.path.dirname(__file__), "data", "sales.csv"),
        help="Output CSV path.",
    )
    parser.add_argument("--rows", type=int, default=N_ROWS)
    args = parser.parse_args()

    df = build_dataset(n_rows=args.rows)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df):,} rows to {args.out}")


if __name__ == "__main__":
    main()