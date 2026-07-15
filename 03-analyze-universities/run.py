"""
03 — University Enrollment Analysis

Analyzes trends in Australian university enrollment, international
student ratios, QS rankings, and field-of-study distributions.
Highlights the Group of Eight universities including university.

Usage:
    python 03-analyze-universities/run.py
"""

import os
import sys

_SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(_SRC))

from data.generator import generate_university_data
from analysis.statistics import (
    university_growth_rates,
    top_universities_by_international_ratio,
    qs_rank_trend,
    field_of_study_comparison,
)
from data.processor import pivot_university_by_year
import pandas as pd


def main():
    print("=" * 55)
    print("  AusData Analytics — 03: University Analysis")
    print("=" * 55)

    raw = pd.DataFrame(generate_university_data())
    df = pivot_university_by_year(raw)

    print("\n1. Top 10 by International Student Ratio (2024):")
    top = top_universities_by_international_ratio(df)
    for _, row in top.iterrows():
        print(f"   {row['university'][:48]:48s} {row['international_pct']:5.1f}%  QS:{row['qs_world_rank']}")

    print("\n2. QS Ranking Trends (university):")
    trend = qs_rank_trend(raw)
    unsw = trend[trend["university"].str.contains("university")]
    for _, row in unsw.iterrows():
        arrow = "+" if row["rank_change"] > 0 else ""
        print(f"   {int(row['year'])}: rank {int(row['qs_world_rank'])} ({arrow}{row['rank_change']:+.0f})")

    print("\n3. Growth Rates (selected universities):")
    growth = university_growth_rates(df)
    latest = growth[growth["year"] == 2024].dropna(subset=["growth_pct"])
    for _, row in latest.nlargest(5, "growth_pct").iterrows():
        print(f"   {row['university'][:48]:48s} +{row['growth_pct']:.1f}% growth")

    print("\n4. Field Distribution (university, 2024):")
    fields = field_of_study_comparison(raw, universities=["University of New South Wales (university Sydney)"])
    for _, row in fields.iterrows():
        print(f"   {row['field_of_study']:25s} {row['pct']:5.1f}%  ({row['total_enrolled']:>6,} students)")


if __name__ == "__main__":
    main()
