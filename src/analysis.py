"""
London Theatre Data Cleaning — Data Analyst Portfolio Project

Clean messy West End theatre event data: parse prices, standardize dates,
remove duplicates, handle missing values, and produce analysis-ready dataset.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def load_raw(data_path: Path) -> pd.DataFrame:
    return pd.read_csv(data_path)


def clean_price(value: object) -> float | None:
    if pd.isna(value):
        return None
    s = str(value).replace("£", "").replace("GBP", "").replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def clean_date(value: object) -> pd.Timestamp | None:
    if pd.isna(value):
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            return pd.to_datetime(value, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.to_datetime(value, errors="coerce")


def standardize_venue(venue: str) -> str:
    v = str(venue).strip()
    if not v.endswith("Theatre") and "Theatre" not in v:
        v = v + " Theatre"
    return v.replace("  ", " ")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    print(f"Raw records: {len(df):,}")
    df = df.drop_duplicates(subset=["event_id", "show_name", "show_date"], keep="first")
    print(f"After dedup: {len(df):,}")

    df["ticket_price_gbp"] = df["ticket_price"].apply(clean_price)
    df["show_date_clean"] = df["show_date"].apply(clean_date)
    df["venue_clean"] = df["venue"].apply(standardize_venue)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["reviews"] = pd.to_numeric(df["reviews"], errors="coerce")

    missing_price = df["ticket_price_gbp"].isna().sum()
    missing_date = df["show_date_clean"].isna().sum()
    print(f"Unparseable prices: {missing_price}")
    print(f"Unparseable dates: {missing_date}")

    df = df.dropna(subset=["ticket_price_gbp", "show_date_clean"])
    df["month"] = df["show_date_clean"].dt.month_name()
    return df


def print_summary(df: pd.DataFrame) -> None:
    print("\n=== Cleaned Theatre Data ===")
    print(f"Events: {len(df):,}")
    print(f"Shows: {df['show_name'].nunique()}")
    print(f"Venues: {df['venue_clean'].nunique()}")
    print(f"Avg ticket price: £{df['ticket_price_gbp'].mean():.2f}")
    print(f"Avg rating: {df['rating'].mean():.2f}")

    print("\n=== Events by Category ===")
    print(df["category"].value_counts().to_string())

    print("\n=== Top Shows by Event Count ===")
    print(df["show_name"].value_counts().head().to_string())


def plot_prices(df: pd.DataFrame, output_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(df["ticket_price_gbp"], bins=30, kde=True, ax=ax, color="purple")
    ax.set_title("Ticket Price Distribution (Cleaned)", fontweight="bold")
    ax.set_xlabel("Price (£)")
    fig.tight_layout()
    fig.savefig(output_dir / "01_ticket_price_distribution.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_show_prices(df: pd.DataFrame, output_dir: Path) -> None:
    show_avg = df.groupby("show_name")["ticket_price_gbp"].mean().sort_values(ascending=True).tail(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    show_avg.plot(kind="barh", ax=ax, color="coral")
    ax.set_title("Average Ticket Price by Show (Top 10)", fontweight="bold")
    ax.set_xlabel("Avg Price (£)")
    fig.tight_layout()
    fig.savefig(output_dir / "02_avg_price_by_show.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_ratings(df: pd.DataFrame, output_dir: Path) -> None:
    rated = df.dropna(subset=["rating"])

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=rated, x="category", y="rating", palette="Set2", ax=ax)
    ax.set_title("Show Ratings by Category", fontweight="bold")
    fig.tight_layout()
    fig.savefig(output_dir / "03_ratings_by_category.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_monthly_events(df: pd.DataFrame, output_dir: Path) -> None:
    monthly = df.groupby("month").size()
    month_order = ["January", "February", "March", "April", "May", "June",
                     "July", "August", "September", "October", "November", "December"]
    monthly = monthly.reindex([m for m in month_order if m in monthly.index])

    fig, ax = plt.subplots(figsize=(10, 5))
    monthly.plot(kind="bar", ax=ax, color="steelblue")
    ax.set_title("Theatre Events by Month", fontweight="bold")
    ax.set_ylabel("Events")
    plt.xticks(rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(output_dir / "04_events_by_month.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def run_analysis(data_path: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    print(f"Loading raw data: {data_path}")
    raw = load_raw(data_path)
    df = clean_data(raw)
    print_summary(df)

    print("\nGenerating visualizations...")
    plot_prices(df, output_dir)
    plot_show_prices(df, output_dir)
    plot_ratings(df, output_dir)
    plot_monthly_events(df, output_dir)

    df.to_csv(output_dir / "cleaned_theatre_events.csv", index=False)
    print(f"\nDone. Outputs saved to: {output_dir.resolve()}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="London Theatre Data Cleaning")
    parser.add_argument("--data", type=Path, default=root / "data" / "theatre_events_raw.csv")
    parser.add_argument("--output", type=Path, default=root / "outputs")
    args = parser.parse_args()
    run_analysis(args.data, args.output)


if __name__ == "__main__":
    main()
