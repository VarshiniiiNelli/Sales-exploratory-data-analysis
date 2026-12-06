
"""Exploratory analysis of the synthetic sales dataset.

Loads the CSV produced by generate_data.py, computes summary statistics
and group-bys, and writes matplotlib charts to outputs/.

Run:
    python generate_data.py
    python analysis.py
"""

from __future__ import annotations

import os
import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))

DATA_PATH = os.path.join(HERE, "data", "sales.csv")
OUTPUT_DIR = os.path.join(HERE, "outputs")

PALETTE = [
    "#3498db",
    "#e67e22",
    "#2ecc71",
    "#9b59b6",
    "#e74c3c"
]


# --------------------------------------------------
# 2. PLOTTING FUNCTIONS
# --------------------------------------------------

def apply_house_style():
    """Apply a consistent style to all charts."""

    plt.style.use("ggplot")

    plt.rcParams.update({
        "figure.figsize": (10, 6),
        "axes.titlesize": 15,
        "axes.labelsize": 11,
        "font.size": 10
    })


def save_figure(fig, output_dir, filename):
    """Save a chart and close the figure."""

    os.makedirs(output_dir, exist_ok=True)

    path = os.path.join(output_dir, filename)

    fig.savefig(path, dpi=160, bbox_inches="tight")

    plt.close(fig)

    return path


# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

def load_data(path: str = DATA_PATH) -> pd.DataFrame:

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} not found. Run generate_data.py first."
        )

    df = pd.read_csv(path, parse_dates=["order_date"])

    # Extract month from order date
    df["month"] = (
        df["order_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    return df


# --------------------------------------------------
# 4. DATA ANALYSIS
# --------------------------------------------------

def summarise(df: pd.DataFrame) -> dict:
    """Compute summary statistics and group-bys."""

    # Revenue by region
    revenue_by_region = (
        df.groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    # Revenue by product category
    revenue_by_category = (
        df.groupby("category")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    # Revenue by sales channel
    revenue_by_channel = (
        df.groupby("channel")["revenue"]
        .sum()
    )

    # Monthly revenue
    monthly = (
        df.groupby("month")["revenue"]
        .sum()
    )

    return {
        "total_revenue": float(df["revenue"].sum()),
        "n_orders": int(len(df)),
        "avg_order_value": float(df["revenue"].mean()),
        "median_order_value": float(df["revenue"].median()),
        "revenue_by_region": revenue_by_region,
        "revenue_by_category": revenue_by_category,
        "revenue_by_channel": revenue_by_channel,
        "monthly": monthly
    }


# --------------------------------------------------
# 5. DATA VISUALIZATION
# --------------------------------------------------

def make_charts(df: pd.DataFrame, summary: dict) -> list[str]:

    apply_house_style()

    written = []

    # 1. Revenue by category (Bar Chart)

    fig, ax = plt.subplots()

    cat = summary["revenue_by_category"]

    ax.bar(
        cat.index,
        cat.values / 1000,
        color=PALETTE[0]
    )

    ax.set_title("Total Revenue by Category")
    ax.set_ylabel("Revenue ($000s)")
    ax.set_xlabel("Category")

    written.append(
        save_figure(fig, OUTPUT_DIR, "revenue_by_category.png")
    )


    # 2. Monthly revenue trend (Line Chart)

    fig, ax = plt.subplots()

    monthly = summary["monthly"]

    ax.plot(
        monthly.index,
        monthly.values / 1000,
        marker="o",
        color=PALETTE[1]
    )

    ax.set_title("Monthly Revenue Trend")
    ax.set_ylabel("Revenue ($000s)")
    ax.set_xlabel("Month")

    fig.autofmt_xdate()

    written.append(
        save_figure(fig, OUTPUT_DIR, "monthly_revenue.png")
    )


    # 3. Revenue by region and channel (Grouped Bar Chart)

    fig, ax = plt.subplots()

    pivot = df.pivot_table(
        index="region",
        columns="channel",
        values="revenue",
        aggfunc="sum"
    ).fillna(0)

    # Ensure both channels exist
    pivot = pivot.reindex(
        columns=["Online", "In-Store"],
        fill_value=0
    )

    x = range(len(pivot.index))

    width = 0.38

    ax.bar(
        [i - width / 2 for i in x],
        pivot["Online"] / 1000,
        width,
        label="Online",
        color=PALETTE[0]
    )

    ax.bar(
        [i + width / 2 for i in x],
        pivot["In-Store"] / 1000,
        width,
        label="In-Store",
        color=PALETTE[2]
    )

    ax.set_xticks(list(x))
    ax.set_xticklabels(pivot.index)

    ax.set_title("Revenue by Region and Channel")
    ax.set_ylabel("Revenue ($000s)")

    ax.legend()

    written.append(
        save_figure(fig, OUTPUT_DIR, "region_channel.png")
    )


    # 4. Order value distribution (Histogram)

    fig, ax = plt.subplots()

    ax.hist(
        df["revenue"],
        bins=40,
        color=PALETTE[4],
        alpha=0.85
    )

    ax.set_title("Distribution of Order Revenue")
    ax.set_xlabel("Order Revenue ($)")
    ax.set_ylabel("Count")

    written.append(
        save_figure(fig, OUTPUT_DIR, "order_value_hist.png")
    )

    return written


# --------------------------------------------------
# 6. MAIN FUNCTION
# --------------------------------------------------

def main():

    df = load_data()

    summary = summarise(df)

    print("\n========== SALES EDA SUMMARY ==========")

    print(f"Orders analysed : {summary['n_orders']:,}")

    print(
        f"Total revenue   : "
        f"${summary['total_revenue']:,.2f}"
    )

    print(
        f"Average order   : "
        f"${summary['avg_order_value']:,.2f}"
    )

    print(
        f"Median order    : "
        f"${summary['median_order_value']:,.2f}"
    )

    print("\nRevenue by region:")

    print(
        (summary["revenue_by_region"] / 1000)
        .round(2)
        .to_string()
    )

    print("\nRevenue by category:")

    print(
        (summary["revenue_by_category"] / 1000)
        .round(2)
        .to_string()
    )

    print("\nRevenue by channel:")

    print(
        summary["revenue_by_channel"]
        .round(2)
        .to_string()
    )

    # Generate charts
    charts = make_charts(df, summary)

    print("\nCharts generated successfully:")

    for path in charts:
        print(f" - {path}")

    print("\nAnalysis completed!")


if __name__ == "__main__":
    main()
