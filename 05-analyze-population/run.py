"""
05 — Population Demographics Analysis

Analyzes population growth, state comparisons, and age
distributions across Australian states and territories.

Usage:
    python 05-analyze-population/run.py
"""

import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

import pandas as pd
from data.generator import generate_population_data
from data.processor import clean_population_data, annual_population_summary
from analysis.statistics import (
    state_comparison,
    age_distribution,
    population_growth,
)


def main():
    print("=" * 55)
    print("  AusData Analytics — 05: Population Analysis")
    print("=" * 55)

    raw = pd.DataFrame(generate_population_data())
    clean = clean_population_data(raw)
    annual = annual_population_summary(clean)

    latest_year = annual["year"].max()
    first_year = annual["year"].min()

    print(f"\n1. Population by State ({latest_year}):")
    comparison = state_comparison(annual)
    for _, row in comparison.iterrows():
        print(f"   {row['state']:<5s} {row['population'] / 1_000_000:>6.2f}M")

    total = comparison["population"].sum()
    print(f"   {'Total':<5s} {total / 1_000_000:>6.2f}M")

    print(f"\n2. Growth from {first_year} to {latest_year}:")
    growth = population_growth(annual)
    for state in annual["state"].unique():
        state_data = growth[growth["state"] == state]
        total_growth = ((state_data[state_data["year"] == latest_year]["population"].values[0] /
                        state_data[state_data["year"] == first_year]["population"].values[0]) - 1) * 100
        avg_growth = state_data["growth_pct"].mean()
        print(f"   {state:<5s} +{total_growth:>5.1f}% total  ({avg_growth:+.2f}%/year avg)")

    print(f"\n3. Age Distribution — NSW ({latest_year}):")
    ages = age_distribution(raw, state="NSW")
    for _, row in ages.iterrows():
        bar = "█" * int(row["pct"] / 2)
        print(f"   {row['age_group']:<8s} {row['pct']:5.1f}% {bar}")


if __name__ == "__main__":
    main()
